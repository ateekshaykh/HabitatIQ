from unittest.mock import MagicMock, patch

from django.test import TestCase, override_settings

from core.models import City, LivabilityMetrics
from services.ai_agent import _get_openai_client, process_chat_message
from services.scoring_engine import calculate_livability_score


def make_city(name, aqi):
    city = City.objects.create(name=name, state='Test State', latitude=1.0, longitude=1.0)
    metrics = LivabilityMetrics(
        city=city, aqi=aqi, avg_temperature=25, population_density=4000, literacy_rate=88, crime_rate=250,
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
    def test_successful_openai_call_returns_ai_text_with_data_backed_cards(self, mock_get_client, _refresh):
        client = MagicMock()
        client.chat.completions.create.side_effect = [completion('recommendation'), completion('Alpha is a great pick.')]
        mock_get_client.return_value = client

        result = process_chat_message('Which city has the cleanest air?')

        self.assertEqual(result['message'], 'Alpha is a great pick.')
        self.assertEqual(result['intent'], 'recommendation')
        self.assertEqual(result['recommendations'][0]['city'], 'Alpha')


class OpenAIClientConfigTests(TestCase):
    @override_settings(OPENAI_API_KEY='test-key')
    def test_client_skips_brotli_and_has_a_timeout(self):
        client = _get_openai_client()
        self.assertEqual(client.default_headers['Accept-Encoding'], 'gzip, deflate')
        self.assertEqual(client.timeout, 30.0)

    @override_settings(OPENAI_API_KEY='')
    def test_no_client_without_a_key(self):
        self.assertIsNone(_get_openai_client())
