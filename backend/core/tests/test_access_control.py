from unittest.mock import patch

from django.core.cache import cache
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from core.auth import issue_token
from core.models import City, LivabilityMetrics
from core.throttles import ChatBurstThrottle, CityDataThrottle, CompareThrottle


@override_settings(ACCESS_CODE='s3cret')
class AccessControlTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()

    def test_protected_endpoint_rejects_missing_token(self):
        self.assertEqual(self.client.get('/api/cities/count/').status_code, 403)

    def test_protected_endpoint_rejects_forged_token(self):
        self.client.credentials(HTTP_AUTHORIZATION='Bearer not-a-real-token')
        self.assertEqual(self.client.get('/api/cities/count/').status_code, 403)

    def test_protected_endpoint_accepts_issued_token(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {issue_token()}')
        self.assertEqual(self.client.get('/api/cities/count/').status_code, 200)

    @override_settings(ACCESS_TOKEN_MAX_AGE=-1)
    def test_expired_token_rejected(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {issue_token()}')
        self.assertEqual(self.client.get('/api/cities/count/').status_code, 403)

    def test_correct_code_returns_working_token(self):
        res = self.client.post('/api/auth/verify/', {'code': 's3cret'}, format='json')
        self.assertEqual(res.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {res.data['token']}")
        self.assertEqual(self.client.get('/api/cities/count/').status_code, 200)

    def test_wrong_code_rejected(self):
        res = self.client.post('/api/auth/verify/', {'code': 'nope'}, format='json')
        self.assertEqual(res.status_code, 401)
        self.assertNotIn('token', res.data)

    def test_required_probe_is_public(self):
        res = self.client.get('/api/auth/verify/')
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.data['required'])
        self.assertFalse(res.data['authenticated'])

    def test_probe_reports_valid_token_as_authenticated(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {issue_token()}')
        self.assertTrue(self.client.get('/api/auth/verify/').data['authenticated'])

    def test_probe_reports_bad_token_as_unauthenticated(self):
        self.client.credentials(HTTP_AUTHORIZATION='Bearer stale-token')
        self.assertFalse(self.client.get('/api/auth/verify/').data['authenticated'])

    def test_code_attempts_are_throttled(self):
        for _ in range(10):
            self.client.post('/api/auth/verify/', {'code': 'nope'}, format='json')
        res = self.client.post('/api/auth/verify/', {'code': 's3cret'}, format='json')
        self.assertEqual(res.status_code, 429)


@override_settings(ACCESS_CODE='')
class NoAccessCodeTests(TestCase):
    def test_open_when_no_code_configured(self):
        self.assertEqual(APIClient().get('/api/cities/count/').status_code, 200)


@override_settings(ACCESS_CODE='')
class ChatThrottleTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()

    @patch('core.views.process_chat_message', return_value={'message': 'hi', 'intent': 'general_question',
                                                           'data': {}, 'recommendations': [], 'follow_up_questions': []})
    def test_chat_is_rate_limited_per_ip(self, _mock):
        with patch.dict(ChatBurstThrottle.THROTTLE_RATES, {'chat_burst': '3/min'}):
            codes = [self.client.post('/api/ai/chat/', {'message': 'hello'}, format='json').status_code
                     for _ in range(4)]
        self.assertEqual(codes, [200, 200, 200, 429])

    @patch('core.views.get_all_cities', return_value=[])
    def test_city_list_is_rate_limited_per_ip(self, _mock):
        with patch.dict(CityDataThrottle.THROTTLE_RATES, {'city_data': '3/min'}):
            codes = [self.client.get('/api/cities/').status_code for _ in range(4)]
        self.assertEqual(codes, [200, 200, 200, 429])

    @patch('core.views.get_city', return_value=None)
    def test_city_detail_is_rate_limited_per_ip(self, _mock):
        with patch.dict(CityDataThrottle.THROTTLE_RATES, {'city_data': '2/min'}):
            codes = [self.client.get('/api/city/Pune/').status_code for _ in range(3)]
        self.assertEqual(codes, [404, 404, 429])

    def test_compare_is_rate_limited_per_ip(self):
        with patch.dict(CompareThrottle.THROTTLE_RATES, {'compare': '2/min'}):
            codes = [self.client.post('/api/compare/', {'cities': ['Pune']}, format='json').status_code
                     for _ in range(3)]
        self.assertEqual(codes, [400, 400, 429])

    def test_overlong_chat_message_rejected(self):
        res = self.client.post('/api/ai/chat/', {'message': 'x' * 501}, format='json')
        self.assertEqual(res.status_code, 400)


@override_settings(ACCESS_CODE='')
class CityLookupEncodingTests(TestCase):
    """The frontend percent-encodes city names in the path (encodeURIComponent)."""

    @patch('services.data_service._refresh_metrics_if_needed')
    def test_city_with_space_and_punctuation_is_found_via_encoded_path(self, _refresh):
        city = City.objects.create(name='Navi Mumbai & Co.', state='Maharashtra', latitude=19.03, longitude=73.0)
        LivabilityMetrics.objects.create(
            city=city, aqi=90, avg_temperature=28, population_density=5000,
            literacy_rate=90, crime_rate=300, livability_score=70,
        )
        res = APIClient().get('/api/city/Navi%20Mumbai%20%26%20Co./')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data['name'], 'Navi Mumbai & Co.')

    def test_unknown_city_returns_404(self):
        self.assertEqual(APIClient().get('/api/city/Nowhere%20Land/').status_code, 404)
