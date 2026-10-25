from unittest.mock import MagicMock, patch

from django.test import TestCase, override_settings
from django.utils import timezone

from core.models import City, LivabilityMetrics
from services.ai_agent import _get_openai_client, process_chat_message
from services.scoring_engine import calculate_livability_score


def make_city(name, aqi):
    city = City.objects.create(name=name, state='Test State', latitude=1.0, longitude=1.0)
    metrics = LivabilityMetrics(
        city=city, aqi=aqi, avg_temperature=25, population_density=4000, literacy_rate=88, crime_rate=250,
        weather_updated_at=timezone.now(),
    )
    metrics.livability_score = calculate_livability_score(metrics)['final_score']
    metrics.save()
    return city


def completion(text):
    """Minimal stand-in for an OpenAI chat completion response."""
    return MagicMock(choices=[MagicMock(message=MagicMock(content=text))])


@override_settings(AI_PROVIDER='openai', OPENAI_API_KEY='test-key')
@patch('services.data_service._refresh_metrics_if_needed')
class OpenAIChatTests(TestCase):
    def setUp(self):
        make_city('Alpha', aqi=40)
        make_city('Beta', aqi=120)

    @patch('services.ai_agent._get_openai_client')
    def test_failed_openai_call_falls_back_to_rule_based_answer(self, mock_get_client, _refresh):
        client = MagicMock()
        client.chat.completions.create.side_effect = RuntimeError('boom: process() takes no keyword arguments')
        mock_get_client.return_value = client

        with self.assertLogs('services.ai_agent', level='WARNING'):
            result = process_chat_message('Suggest a city for my family')

        self.assertTrue(result['recommendations'], 'visitors still get recommendations')
        self.assertNotIn('boom', result['message'])
        self.assertNotIn('encountered an error', result['message'])
        # One failed call is enough; it must not retry the second request against a broken API.
        self.assertEqual(client.chat.completions.create.call_count, 1)

    @patch('services.ai_agent._get_openai_client')
    def test_rules_decide_intent_so_model_cannot_drop_the_cards(self, mock_get_client, _refresh):
        client = MagicMock()
        # Only the answer call happens; the model is never asked to classify a message the rules recognise.
        client.chat.completions.create.side_effect = [completion('Alpha is a great pick.')]
        mock_get_client.return_value = client

        result = process_chat_message('Which city has the cleanest air?')

        self.assertEqual(result['message'], 'Alpha is a great pick.')
        self.assertEqual(result['intent'], 'recommendation')
        self.assertEqual(result['recommendations'][0]['city'], 'Alpha')
        self.assertEqual(client.chat.completions.create.call_count, 1)

    @patch('services.ai_agent._get_openai_client')
    def test_comparison_answer_carries_city_data_for_the_comparison_view(self, mock_get_client, _refresh):
        client = MagicMock()
        client.chat.completions.create.side_effect = [completion('Alpha wins on air quality.')]
        mock_get_client.return_value = client

        result = process_chat_message('Compare Alpha and Beta')

        self.assertEqual(result['intent'], 'comparison')
        self.assertEqual({c['name'] for c in result['data']['comparison']}, {'Alpha', 'Beta'})

    @patch('services.ai_agent._get_openai_client')
    def test_city_answer_carries_city_data_for_the_city_card(self, mock_get_client, _refresh):
        client = MagicMock()
        client.chat.completions.create.side_effect = [completion('Alpha has clean air.')]
        mock_get_client.return_value = client

        result = process_chat_message('City details for alpha')

        self.assertEqual(result['intent'], 'city_info')
        self.assertEqual(result['data']['city']['name'], 'Alpha')

    @patch('services.ai_agent._get_openai_client')
    def test_named_city_data_is_sent_even_when_the_question_is_not_a_details_request(self, mock_get_client, _refresh):
        client = MagicMock()
        client.chat.completions.create.side_effect = [completion('Beta is a mixed picture.')]
        mock_get_client.return_value = client

        # Rules read this as a recommendation, which used to send only the top cities and no data for Beta.
        result = process_chat_message('Is Beta good for living?')

        messages = client.chat.completions.create.call_args.kwargs['messages']
        self.assertIn('Available cities: Alpha, Beta', messages[0]['content'])
        self.assertIn('"name": "Beta"', messages[1]['content'])
        self.assertEqual(result['data']['city']['name'], 'Beta')

    @patch('services.ai_agent._get_openai_client')
    def test_model_classifies_messages_the_rules_cannot_place(self, mock_get_client, _refresh):
        client = MagicMock()
        client.chat.completions.create.side_effect = [completion('general_question'), completion('Scores blend metrics.')]
        mock_get_client.return_value = client

        result = process_chat_message('How is the score calculated?')

        self.assertEqual(result['intent'], 'general_question')
        self.assertEqual(result['recommendations'], [])
        self.assertEqual(client.chat.completions.create.call_count, 2)


@override_settings(AI_PROVIDER='openai', OPENAI_API_KEY='test-key')
@patch('services.data_service._refresh_metrics_if_needed')
class ConversationContextTests(TestCase):
    """Follow-ups refer to the cities already being discussed; nothing is guessed when no city is known."""

    def setUp(self):
        make_city('Alpha', aqi=40)
        make_city('Beta', aqi=120)
        make_city('Gamma', aqi=10)  # the best city overall, which must not leak into an Alpha/Beta conversation
        self.history = [
            {'role': 'user', 'content': 'Compare Alpha and Beta'},
            {'role': 'assistant', 'content': 'Alpha is cleaner.', 'cities': ['Alpha', 'Beta']},
        ]

    @patch('services.ai_agent._get_openai_client')
    def test_follow_up_without_a_city_uses_the_cities_of_the_conversation(self, mock_get_client, _refresh):
        client = MagicMock()
        client.chat.completions.create.side_effect = [completion('Here is the breakdown.')]
        mock_get_client.return_value = client

        result = process_chat_message('Show me the detailed breakdown', self.history)

        self.assertEqual(result['intent'], 'comparison')
        self.assertEqual({c['name'] for c in result['data']['comparison']}, {'Alpha', 'Beta'})
        sent = client.chat.completions.create.call_args.kwargs['messages']
        self.assertNotIn('Gamma', sent[-1]['content'])
        self.assertIn('Alpha, Beta', sent[-1]['content'])
        # The earlier turns are passed to the model so it can follow the conversation.
        self.assertEqual([m['role'] for m in sent[1:-1]], ['user', 'assistant'])

    @override_settings(AI_PROVIDER='rule_based')
    def test_rule_based_follow_up_also_uses_the_conversation(self, _refresh):
        result = process_chat_message('Show me the detailed breakdown', self.history)

        self.assertEqual({c['name'] for c in result['data']['comparison']}, {'Alpha', 'Beta'})

    @patch('services.ai_agent._get_openai_client')
    def test_follow_up_with_no_known_city_asks_which_city(self, mock_get_client, _refresh):
        client = MagicMock()
        mock_get_client.return_value = client

        result = process_chat_message('Show me the detailed breakdown', [])

        self.assertEqual(result['intent'], 'clarification')
        self.assertIn('Which city', result['message'])
        self.assertEqual(result['data'], {})
        self.assertEqual(result['recommendations'], [])
        client.chat.completions.create.assert_not_called()

    @patch('services.ai_agent._get_openai_client')
    def test_comparison_without_two_cities_asks_which_cities(self, mock_get_client, _refresh):
        mock_get_client.return_value = MagicMock()

        none_named = process_chat_message('Compare two cities for me', [])
        one_named = process_chat_message('Compare Alpha with another city', [])

        self.assertEqual(none_named['intent'], 'clarification')
        self.assertIn('Which cities', none_named['message'])
        self.assertEqual(one_named['intent'], 'clarification')
        self.assertIn('compare Alpha with', one_named['message'])

    @patch('services.ai_agent._get_openai_client')
    def test_questions_about_how_scores_work_are_not_treated_as_follow_ups(self, mock_get_client, _refresh):
        client = MagicMock()
        client.chat.completions.create.side_effect = [completion('general_question'), completion('Scores blend metrics.')]
        mock_get_client.return_value = client

        result = process_chat_message('Explain how the score breakdown is calculated', [])

        self.assertNotEqual(result['intent'], 'clarification')

    @patch('services.ai_agent._get_openai_client')
    def test_details_of_two_named_cities_is_a_comparison(self, mock_get_client, _refresh):
        client = MagicMock()
        client.chat.completions.create.side_effect = [completion('Both are fine.')]
        mock_get_client.return_value = client

        result = process_chat_message('Show me the detailed breakdown of Alpha and Beta', [])

        self.assertEqual({c['name'] for c in result['data']['comparison']}, {'Alpha', 'Beta'})

    @patch('services.ai_agent._get_openai_client')
    def test_a_new_question_that_names_a_city_ignores_the_old_conversation(self, mock_get_client, _refresh):
        client = MagicMock()
        client.chat.completions.create.side_effect = [completion('Gamma is lovely.')]
        mock_get_client.return_value = client

        result = process_chat_message('Tell me about Gamma', self.history)

        self.assertEqual(result['data']['city']['name'], 'Gamma')

    def test_malformed_history_is_ignored(self, _refresh):
        result = process_chat_message('Show me the detailed breakdown', ['x', {'role': 'system', 'content': 'hi'}, {'role': 'user'}])

        self.assertEqual(result['intent'], 'clarification')


@override_settings(AI_PROVIDER='rule_based')
@patch('services.data_service._refresh_metrics_if_needed')
class CityNameMatchingTests(TestCase):
    """Alternate names and typos resolve to the right city; unsure matches are checked with the user."""

    def setUp(self):
        for name in ['Bengaluru', 'Mangalore', 'Chennai', 'Madurai', 'Mumbai', 'Pune', 'Delhi', 'Kolkata', 'Thiruvananthapuram']:
            make_city(name, aqi=50)

    def test_alternate_names_resolve_to_the_database_city(self, _refresh):
        from services.ai_agent import _extract_cities_from_message as extract

        self.assertEqual(extract('Compare Mumbai vs Bangalore'), ['Mumbai', 'Bengaluru'])
        self.assertEqual(extract('tell me about Bombay'), ['Mumbai'])
        self.assertEqual(extract('Calcutta or Madras'), ['Kolkata', 'Chennai'])
        self.assertEqual(extract('trivandrum details'), ['Thiruvananthapuram'])

    def test_a_similar_looking_city_is_never_picked_by_mistake(self, _refresh):
        from services.ai_agent import _extract_cities_from_message as extract

        # Plain fuzzy matching would read these as Mangalore and Madurai.
        self.assertEqual(extract('Banglore'), ['Bengaluru'])
        self.assertEqual(extract('Madras'), ['Chennai'])

    def test_near_certain_typos_are_accepted(self, _refresh):
        from services.ai_agent import _extract_cities_from_message as extract

        self.assertEqual(extract('Dehli'), ['Delhi'])
        self.assertEqual(extract('Chenai'), ['Chennai'])
        self.assertEqual(extract('Kolkatta'), ['Kolkata'])

    def test_a_less_certain_spelling_asks_did_you_mean(self, _refresh):
        result = process_chat_message('Tell me about Puna')

        self.assertEqual(result['intent'], 'clarification')
        self.assertIn('Did you mean Pune?', result['message'])
        self.assertEqual(result['follow_up_questions'], ['Tell me about Pune'])
        self.assertEqual(result['data'], {})

    def test_did_you_mean_keeps_the_other_city_of_a_comparison(self, _refresh):
        result = process_chat_message('Compare Delhi and Puna')

        self.assertEqual(result['intent'], 'clarification')
        self.assertIn('Did you mean Pune?', result['message'])
        self.assertEqual(result['follow_up_questions'], ['Compare Delhi and Pune'])

    def test_ordinary_questions_are_not_mistaken_for_cities(self, _refresh):
        from services.ai_agent import _extract_cities_from_message as extract, _suggest_city as suggest

        for question in [
            'Which city has the cleanest air?', 'How is the livability score calculated?', 'Is it safe in India?',
            'Tell me about Indian cities', 'Is Goa a good place?', 'Best cities for retirees', 'Thanks a lot!',
        ]:
            with self.subTest(question):
                self.assertEqual(extract(question), [])
                self.assertIsNone(suggest(question, []))

    def test_cities_come_back_in_the_order_they_were_typed(self, _refresh):
        from services.ai_agent import _extract_cities_from_message as extract

        self.assertEqual(extract('Compare Pune and Bengaluru'), ['Pune', 'Bengaluru'])
        self.assertEqual(extract('Compare Bengaluru and Pune'), ['Bengaluru', 'Pune'])


class OpenAIClientConfigTests(TestCase):
    @override_settings(OPENAI_API_KEY='test-key')
    def test_client_skips_brotli_and_has_a_timeout(self):
        client = _get_openai_client()
        self.assertEqual(client.default_headers['Accept-Encoding'], 'gzip, deflate')
        self.assertEqual(client.timeout, 30.0)

    @override_settings(OPENAI_API_KEY='')
    def test_no_client_without_a_key(self):
        self.assertIsNone(_get_openai_client())


@override_settings(AI_PROVIDER='none')
class RecommendationLookupFailureTests(TestCase):
    """When the top-cities lookup comes back empty the reply says so instead of claiming to recommend."""

    @patch('services.ai_agent.get_top_cities', return_value=[])
    def test_empty_lookup_is_reported_and_suggestions_are_distinct(self, _top):
        result = process_chat_message('Suggest a city for my family')

        self.assertNotIn('top recommended', result['message'])
        self.assertIn("couldn't load", result['message'])
        self.assertEqual(result['recommendations'], [])
        self.assertEqual(len(result['follow_up_questions']), len(set(result['follow_up_questions'])))


@override_settings(AI_PROVIDER='openai', OPENAI_API_KEY='test-key')
@patch('services.data_service._refresh_metrics_if_needed')
class RecommendationOrderTests(TestCase):
    """The written answer must follow the ranking the cards show, so the model is told not to re-rank."""

    def setUp(self):
        for name, aqi in [('Alpha', 40), ('Beta', 20), ('Gamma', 30), ('Delta', 90)]:
            make_city(name, aqi=aqi)

    @patch('services.ai_agent._get_openai_client')
    def test_prompt_pins_the_order_of_the_cards(self, mock_get_client, _refresh):
        client = MagicMock()
        client.chat.completions.create.return_value = completion('Beta, Gamma, Alpha.')
        mock_get_client.return_value = client

        result = process_chat_message('Which city has the cleanest air?')

        user_prompt = client.chat.completions.create.call_args.kwargs['messages'][-1]['content']
        self.assertEqual([r['city'] for r in result['recommendations']], ['Beta', 'Gamma', 'Alpha'])
        self.assertIn('Beta, Gamma, Alpha in exactly that order', user_prompt)
