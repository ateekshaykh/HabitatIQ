from unittest.mock import MagicMock, patch

import requests
from django.core.cache import cache
from django.test import SimpleTestCase, TestCase, override_settings

from core.models import City, LivabilityMetrics
from services import data_service
from services.external_api_service import (
    BULK_CHUNK_SIZE,
    ExternalAPIError,
    _get,
    fetch_live_data_for_locations,
    fetch_live_weather_and_aqi,
)


def response(payload=None, status=200, headers=None):
    """A stand-in for requests.Response."""
    mock = MagicMock()
    mock.status_code = status
    mock.headers = headers or {}
    mock.json.return_value = payload
    if status >= 400:
        mock.raise_for_status.side_effect = requests.HTTPError(response=mock)
    return mock


def weather_for(count, start=20.0):
    return [{"current": {"temperature_2m": start + i}} for i in range(count)]


def aqi_for(count, start=50):
    return [{"current": {"us_aqi": start + i}} for i in range(count)]


class BulkFetchTests(SimpleTestCase):
    @patch('services.external_api_service.requests.get')
    def test_many_places_cost_two_requests(self, mock_get):
        mock_get.side_effect = [response(weather_for(3)), response(aqi_for(3))]

        results = fetch_live_data_for_locations([(19.0, 72.0), (18.5, 73.8), (28.7, 77.1)])

        self.assertEqual(mock_get.call_count, 2)
        weather_params = mock_get.call_args_list[0].kwargs['params']
        self.assertEqual(weather_params['latitude'], '19.0,18.5,28.7')
        self.assertEqual(weather_params['longitude'], '72.0,73.8,77.1')
        self.assertEqual(results, [
            {'avg_temperature': 20.0, 'aqi': 50},
            {'avg_temperature': 21.0, 'aqi': 51},
            {'avg_temperature': 22.0, 'aqi': 52},
        ])

    @patch('services.external_api_service.requests.get')
    def test_one_place_comes_back_as_an_object_not_a_list(self, mock_get):
        mock_get.side_effect = [response({"current": {"temperature_2m": 26.84}}), response({"current": {"us_aqi": 124.6}})]

        results = fetch_live_data_for_locations([(18.5, 73.8)])

        self.assertEqual(results, [{'avg_temperature': 26.8, 'aqi': 125}])

    @patch('services.external_api_service.requests.get')
    def test_a_place_with_a_missing_reading_is_none_and_the_rest_are_kept(self, mock_get):
        weather = weather_for(2)
        weather[0]['current']['temperature_2m'] = None
        mock_get.side_effect = [response(weather), response(aqi_for(2))]

        results = fetch_live_data_for_locations([(1.0, 1.0), (2.0, 2.0)])

        self.assertIsNone(results[0])
        self.assertEqual(results[1], {'avg_temperature': 21.0, 'aqi': 51})

    @patch('services.external_api_service.requests.get')
    def test_large_lists_are_split_into_chunks(self, mock_get):
        total = BULK_CHUNK_SIZE + 5
        mock_get.side_effect = [
            response(weather_for(BULK_CHUNK_SIZE)), response(aqi_for(BULK_CHUNK_SIZE)),
            response(weather_for(5)), response(aqi_for(5)),
        ]

        results = fetch_live_data_for_locations([(float(i), float(i)) for i in range(total)])

        self.assertEqual(mock_get.call_count, 4)
        self.assertEqual(len(results), total)
        self.assertTrue(all(results))

    @patch('services.external_api_service.requests.get')
    def test_a_failed_request_gives_none_for_every_place_instead_of_raising(self, mock_get):
        mock_get.return_value = response(status=500)

        with self.assertLogs('services.external_api_service', level='WARNING'):
            results = fetch_live_data_for_locations([(1.0, 1.0), (2.0, 2.0)])

        self.assertEqual(results, [None, None])

    @patch('services.external_api_service.requests.get')
    def test_a_response_with_the_wrong_number_of_places_is_rejected(self, mock_get):
        mock_get.side_effect = [response(weather_for(2)), response(aqi_for(3))]

        with self.assertLogs('services.external_api_service', level='WARNING'):
            results = fetch_live_data_for_locations([(1.0, 1.0), (2.0, 2.0), (3.0, 3.0)])

        self.assertEqual(results, [None, None, None])


def waqi(aqi=157, temperature=22.46, status='ok'):
    if status != 'ok':
        return {'status': status, 'data': 'Invalid key'}
    iaqi = {'t': {'v': temperature}} if temperature is not None else {}
    return {'status': 'ok', 'data': {'aqi': aqi, 'iaqi': iaqi}}


@override_settings(AQI_API_KEY='test-token', WAQI_API_URL='https://waqi.test')
class FallbackSourceTests(SimpleTestCase):
    @patch('services.external_api_service.requests.get')
    def test_waqi_fills_places_open_meteo_refused(self, mock_get):
        mock_get.side_effect = [response(status=429, headers={'Retry-After': '0'}), response(status=429), response(waqi())]

        with self.assertLogs('services.external_api_service', level='WARNING'):
            with patch('services.external_api_service.time.sleep'):
                results = fetch_live_data_for_locations([(19.0, 72.0)])

        self.assertEqual(results, [{'avg_temperature': 22.5, 'aqi': 157}])
        url = mock_get.call_args.args[0]
        self.assertEqual(url, 'https://waqi.test/feed/geo:19.0;72.0/')
        self.assertEqual(mock_get.call_args.kwargs['params'], {'token': 'test-token'})

    @patch('services.external_api_service.requests.get')
    def test_waqi_is_not_called_when_open_meteo_works(self, mock_get):
        mock_get.side_effect = [response(weather_for(1)), response(aqi_for(1))]

        fetch_live_data_for_locations([(19.0, 72.0)])

        self.assertEqual(mock_get.call_count, 2)

    @patch('services.external_api_service.requests.get')
    def test_station_without_a_reading_gives_none(self, mock_get):
        mock_get.side_effect = [response(status=500), response(waqi(aqi='-'))]

        with self.assertLogs('services.external_api_service', level='WARNING'):
            results = fetch_live_data_for_locations([(19.0, 72.0)])

        self.assertEqual(results, [None])

    @patch('services.external_api_service.requests.get')
    def test_station_without_temperature_gives_none(self, mock_get):
        mock_get.side_effect = [response(status=500), response(waqi(temperature=None))]

        with self.assertLogs('services.external_api_service', level='WARNING'):
            results = fetch_live_data_for_locations([(19.0, 72.0)])

        self.assertEqual(results, [None])

    @patch('services.external_api_service.requests.get')
    def test_waqi_error_status_gives_none(self, mock_get):
        mock_get.side_effect = [response(status=500), response(waqi(status='error'))]

        with self.assertLogs('services.external_api_service', level='WARNING'):
            results = fetch_live_data_for_locations([(19.0, 72.0)])

        self.assertEqual(results, [None])

    @patch('services.external_api_service.requests.get')
    def test_single_place_fetch_uses_waqi_too(self, mock_get):
        mock_get.side_effect = [response(status=500), response(waqi())]

        with self.assertLogs('services.external_api_service', level='WARNING'):
            result = fetch_live_weather_and_aqi(19.0, 72.0)

        self.assertEqual(result, {'avg_temperature': 22.5, 'aqi': 157})

    @override_settings(AQI_API_KEY='')
    @patch('services.external_api_service.requests.get')
    def test_no_token_means_no_fallback(self, mock_get):
        mock_get.return_value = response(status=500)

        with self.assertLogs('services.external_api_service', level='WARNING'):
            results = fetch_live_data_for_locations([(19.0, 72.0)])

        self.assertEqual(results, [None])
        self.assertEqual(mock_get.call_count, 1)


class RateLimitRetryTests(SimpleTestCase):
    @patch('services.external_api_service.time.sleep')
    @patch('services.external_api_service.requests.get')
    def test_a_429_waits_for_the_time_the_server_asks_and_tries_again(self, mock_get, mock_sleep):
        mock_get.side_effect = [response(status=429, headers={'Retry-After': '2'}), response({'ok': True})]

        self.assertEqual(_get('https://example.test', {}), {'ok': True})
        mock_sleep.assert_called_once_with(2.0)
        self.assertEqual(mock_get.call_count, 2)

    @patch('services.external_api_service.time.sleep')
    @patch('services.external_api_service.requests.get')
    def test_the_wait_is_capped_so_a_request_never_hangs(self, mock_get, mock_sleep):
        mock_get.side_effect = [response(status=429, headers={'Retry-After': '600'}), response({'ok': True})]

        _get('https://example.test', {})

        mock_sleep.assert_called_once_with(3.0)

    @patch('services.external_api_service.time.sleep')
    @patch('services.external_api_service.requests.get')
    def test_it_only_retries_once(self, mock_get, mock_sleep):
        mock_get.return_value = response(status=429)

        with self.assertRaises(ExternalAPIError) as caught:
            _get('https://example.test', {})

        self.assertEqual(caught.exception.status_code, 429)
        self.assertEqual(mock_get.call_count, 2)

    @patch('services.external_api_service.time.sleep')
    @patch('services.external_api_service.requests.get')
    def test_the_servers_reason_for_refusing_is_kept_for_the_log(self, mock_get, mock_sleep):
        mock_get.return_value = response(
            {"error": True, "reason": "Daily API request limit exceeded. Please try again tomorrow."}, status=429
        )

        with self.assertRaises(ExternalAPIError) as caught:
            _get('https://example.test', {})

        self.assertEqual(
            str(caught.exception), 'HTTP error 429 (Daily API request limit exceeded. Please try again tomorrow.)'
        )

    @patch('services.external_api_service.time.sleep')
    @patch('services.external_api_service.requests.get')
    def test_a_refusal_without_a_readable_reason_still_reports_the_status(self, mock_get, mock_sleep):
        mock_get.return_value = response(status=500)
        mock_get.return_value.json.side_effect = ValueError('not json')

        with self.assertRaises(ExternalAPIError) as caught:
            _get('https://example.test', {})

        self.assertEqual(str(caught.exception), 'HTTP error 500')

    @patch('services.external_api_service.time.sleep')
    @patch('services.external_api_service.requests.get')
    def test_other_errors_are_not_retried(self, mock_get, mock_sleep):
        mock_get.return_value = response(status=500)

        with self.assertRaises(ExternalAPIError):
            _get('https://example.test', {})

        self.assertEqual(mock_get.call_count, 1)
        mock_sleep.assert_not_called()


class BatchedRefreshTests(TestCase):
    def setUp(self):
        cache.clear()

    def make_cities(self, count):
        return [
            City.objects.create(name=f'City{i}', state='State', latitude=10.0 + i, longitude=70.0 + i)
            for i in range(count)
        ]

    @patch('services.data_service.fetch_live_weather_and_aqi')
    @patch('services.data_service.fetch_live_data_for_locations')
    def test_listing_all_cities_asks_for_live_data_once(self, mock_bulk, mock_single):
        self.make_cities(5)
        mock_bulk.side_effect = lambda places: [{'avg_temperature': 20.0 + i, 'aqi': 40 + i} for i in range(len(places))]

        data_service.get_all_cities()

        mock_bulk.assert_called_once()
        self.assertEqual(len(mock_bulk.call_args.args[0]), 5)
        mock_single.assert_not_called()
        self.assertEqual(LivabilityMetrics.objects.count(), 5)
        self.assertEqual(sorted(LivabilityMetrics.objects.values_list('aqi', flat=True)), [40, 41, 42, 43, 44])

    @patch('services.data_service.fetch_live_weather_and_aqi')
    @patch('services.data_service.fetch_live_data_for_locations')
    def test_when_the_batch_fails_cities_get_defaults_without_a_burst_of_single_requests(self, mock_bulk, mock_single):
        self.make_cities(4)
        mock_bulk.return_value = [None, None, None, None]

        data_service.get_all_cities()

        mock_single.assert_not_called()
        self.assertEqual(LivabilityMetrics.objects.count(), 4)

    @patch('services.data_service.fetch_live_data_for_locations')
    def test_cities_with_fresh_data_cause_no_request_at_all(self, mock_bulk):
        self.make_cities(3)
        mock_bulk.side_effect = lambda places: [{'avg_temperature': 25.0, 'aqi': 60}] * len(places)
        data_service.get_all_cities()
        mock_bulk.reset_mock()

        data_service.get_all_cities()

        mock_bulk.assert_not_called()

    @patch('services.data_service.fetch_live_data_for_locations')
    def test_a_later_refresh_replaces_default_values_with_real_ones(self, mock_bulk):
        from datetime import timedelta

        from django.utils import timezone

        self.make_cities(2)
        mock_bulk.return_value = [None, None]
        data_service.get_all_cities()
        self.assertEqual(set(LivabilityMetrics.objects.values_list('aqi', flat=True)), {100})

        cache.clear()  # the failed attempt above started a cool-down; pretend it has passed
        LivabilityMetrics.objects.update(weather_updated_at=timezone.now() - timedelta(hours=2))
        mock_bulk.return_value = [{'avg_temperature': 31.0, 'aqi': 150}, {'avg_temperature': 18.0, 'aqi': 35}]
        data_service.get_all_cities()

        self.assertEqual(sorted(LivabilityMetrics.objects.values_list('aqi', flat=True)), [35, 150])


class FreshnessTests(TestCase):
    """Only a real live reading counts as fresh; fallback defaults are retried."""

    def setUp(self):
        cache.clear()
        self.city = City.objects.create(name='Pune', state='Maharashtra', latitude=18.5, longitude=73.8)

    def metrics(self):
        return LivabilityMetrics.objects.get(city=self.city)

    @patch('services.data_service.fetch_live_data_for_locations', return_value=[None])
    def test_a_failed_fetch_leaves_the_defaults_marked_as_not_fetched(self, _bulk):
        data_service.get_all_cities()

        self.assertEqual((self.metrics().aqi, self.metrics().avg_temperature), (100, 25.0))
        self.assertIsNone(self.metrics().weather_updated_at)

    @patch('services.data_service.fetch_live_data_for_locations')
    def test_defaults_are_retried_once_the_cool_down_is_over(self, mock_bulk):
        mock_bulk.return_value = [None]
        data_service.get_all_cities()
        cache.clear()
        mock_bulk.return_value = [{'avg_temperature': 27.0, 'aqi': 90}]

        data_service.get_all_cities()

        self.assertEqual((self.metrics().aqi, self.metrics().avg_temperature), (90, 27.0))
        self.assertIsNotNone(self.metrics().weather_updated_at)

    @patch('services.data_service.fetch_live_data_for_locations')
    def test_a_failure_pauses_further_attempts_for_a_few_minutes(self, mock_bulk):
        mock_bulk.return_value = [None]
        data_service.get_all_cities()
        data_service.get_all_cities()
        data_service.get_all_cities()

        mock_bulk.assert_called_once()

    @patch('services.data_service.fetch_live_weather_and_aqi', return_value=None)
    def test_a_single_city_lookup_respects_the_pause_too(self, mock_single):
        data_service.get_city('Pune')
        data_service.get_city('Pune')

        mock_single.assert_called_once()

    @patch('services.data_service.fetch_live_data_for_locations')
    def test_the_saved_time_is_what_decides_freshness_not_the_last_save(self, mock_bulk):
        from datetime import timedelta

        from django.utils import timezone

        mock_bulk.return_value = [{'avg_temperature': 27.0, 'aqi': 90}]
        data_service.get_all_cities()
        mock_bulk.reset_mock()
        # Saving the row again (which changes updated_at) must not make the reading look newer than it is.
        LivabilityMetrics.objects.update(weather_updated_at=timezone.now() - timedelta(hours=2))
        self.metrics().save()

        data_service.get_all_cities()

        mock_bulk.assert_called_once()

    @patch('services.data_service.fetch_live_data_for_locations')
    def test_the_time_of_the_last_live_reading_is_in_the_api_data(self, mock_bulk):
        mock_bulk.return_value = [{'avg_temperature': 27.0, 'aqi': 90}]
        data_service.get_all_cities()

        city = data_service.get_city('Pune')

        self.assertIsNotNone(city['metrics']['weather_updated_at'])
