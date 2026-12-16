from unittest.mock import MagicMock, patch

import requests
from django.test import TestCase, override_settings

from core.tests.test_ai_agent import make_city
from services import jev_client
from services.ai_agent import process_chat_message


def jev_response(intent='recommendation', metric='aqi', follow_up=0.02, probability=0.95):
    """Minimal stand-in for a System One response."""
    response = MagicMock()
    response.json.return_value = {'answers': {
        'intent': {'type': 'choice', 'choice': intent, 'probabilities': {intent: probability}},
        'metric': {'type': 'choice', 'choice': metric, 'probabilities': {metric: probability}},
        'is_follow_up': {'type': 'noul', 'noul': follow_up},
    }}
    return response


@override_settings(JEV_ENABLED=True, TYPESAFE_API_KEY='test-key')
class JevClientTests(TestCase):
    def test_sends_only_the_message_and_the_discussed_city_names(self):
        with patch('services.jev_client.requests.post', return_value=jev_response()) as post:
            jev_client.read_message('And the air there?', ['Pune'])

        self.assertEqual(post.call_args.kwargs['json']['state'],
                         {'message': 'And the air there?', 'cities_discussed_earlier': ['Pune']})
        self.assertEqual(post.call_args.kwargs['headers'], {'Authorization': 'Bearer test-key'})
        self.assertEqual(post.call_args.kwargs['timeout'], jev_client.JEV_TIMEOUT_SECONDS)

    def test_keeps_only_the_answers_it_is_sure_of(self):
        with patch('services.jev_client.requests.post', return_value=jev_response(probability=0.5, follow_up=0.5)):
            self.assertEqual(jev_client.read_message('Hmm', []), {})

        with patch('services.jev_client.requests.post', return_value=jev_response(follow_up=0.9)):
            self.assertEqual(jev_client.read_message('Hmm', []),
                             {'intent': 'recommendation', 'metric': 'aqi', 'is_follow_up': True})

    def test_a_failure_or_an_unexpected_reply_is_ignored(self):
        broken = MagicMock()
        broken.json.return_value = {'unexpected': True}
        for outcome in ({'side_effect': requests.Timeout()}, {'return_value': broken}):
            with patch('services.jev_client.requests.post', **outcome), self.assertLogs('services.jev_client'):
                self.assertEqual(jev_client.read_message('Hi', []), {})

    def test_nothing_is_sent_when_switched_off_or_without_a_key(self):
        for overrides in ({'JEV_ENABLED': False}, {'TYPESAFE_API_KEY': ''}):
            with override_settings(**overrides), patch('services.jev_client.requests.post') as post:
                self.assertEqual(jev_client.read_message('Hi', []), {})
            post.assert_not_called()


@override_settings(JEV_ENABLED=True, TYPESAFE_API_KEY='test-key', AI_PROVIDER='rule_based')
@patch('services.data_service._refresh_metrics_if_needed')
class JevChatTests(TestCase):
    def setUp(self):
        make_city('Alpha', aqi=40)
        make_city('Beta', aqi=120)
        make_city('Gamma', aqi=10)
        self.history = [
            {'role': 'user', 'content': 'Compare Alpha and Beta'},
            {'role': 'assistant', 'content': 'Alpha is cleaner.', 'cities': ['Alpha', 'Beta']},
        ]

    def ask(self, message, history=None, **reading):
        with patch('services.jev_client.requests.post', return_value=jev_response(**reading)):
            return process_chat_message(message, history)

    def test_a_meaning_the_keywords_miss_ranks_by_the_right_metric(self, _refresh):
        result = self.ask('My daughter has asthma, where should we move?')

        self.assertEqual(result['intent'], 'recommendation')
        self.assertEqual([r['city'] for r in result['recommendations']], ['Gamma', 'Alpha', 'Beta'])
        self.assertEqual(result['recommendations'][0]['metric'], 'aqi')

    def test_overall_livability_overrides_an_accidental_keyword(self, _refresh):
        # "fair" contains "air"
        result = self.ask('Which city has a fair cost of living?', metric='livability_score')

        self.assertEqual(result['recommendations'][0]['metric'], 'livability_score')

    def test_finds_a_follow_up_the_wording_rule_misses(self, _refresh):
        result = self.ask('And the pollution there?', self.history, intent='comparison', follow_up=0.95)

        self.assertEqual([c['name'] for c in result['data']['comparison']], ['Alpha', 'Beta'])

    def test_a_request_for_new_suggestions_is_not_turned_into_a_follow_up(self, _refresh):
        result = self.ask('Now suggest something completely different', self.history, follow_up=0.95,
                          metric='livability_score')

        self.assertEqual(result['intent'], 'recommendation')

    def test_city_info_without_a_city_falls_back_to_the_rules(self, _refresh):
        result = self.ask('Suggest something', intent='city_info')

        self.assertEqual(result['intent'], 'recommendation')

    def test_chat_still_answers_when_jev_is_unreachable(self, _refresh):
        with patch('services.jev_client.requests.post', side_effect=requests.ConnectionError()):
            result = process_chat_message('Which city has the cleanest air?')

        self.assertEqual(result['intent'], 'recommendation')
        self.assertEqual(result['recommendations'][0]['city'], 'Gamma')
