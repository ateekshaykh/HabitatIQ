from datetime import timedelta
from unittest.mock import MagicMock, patch

import requests
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from core.models import City, LivabilityMetrics
from services.data_service import get_city, get_comparison_data
from services.external_api_service import fetch_live_weather_and_aqi
from services.scoring_engine import calculate_livability_score


WEATHER_RESPONSE = {
    "current": {
        "time": "2026-07-12T11:30",
        "interval": 900,
        "temperature_2m": 28.7,
    }
}

AQI_RESPONSE = {
    "current": {
        "time": "2026-07-12T11:00",
        "interval": 3600,
        "us_aqi": 51,
    }
}


def _mock_response(payload: dict, status_code: int = 200) -> MagicMock:
    response = MagicMock()
    response.status_code = status_code
    response.json.return_value = payload
    response.raise_for_status.return_value = None
    if status_code >= 400:
        response.raise_for_status.side_effect = requests.HTTPError(
            response=response
        )
    return response


class ExternalAPIServiceTests(TestCase):
    @patch("services.external_api_service.requests.get")
    def test_fetch_live_weather_and_aqi_parses_open_meteo_response(self, mock_get):
        mock_get.side_effect = [
            _mock_response(WEATHER_RESPONSE),
            _mock_response(AQI_RESPONSE),
        ]

        result = fetch_live_weather_and_aqi(19.076, 72.8777)

        self.assertEqual(result, {"avg_temperature": 28.7, "aqi": 51})
        self.assertEqual(mock_get.call_count, 2)

        weather_call = mock_get.call_args_list[0]
        self.assertEqual(
            weather_call.args[0], "https://api.open-meteo.com/v1/forecast"
        )
        self.assertEqual(
            weather_call.kwargs["params"]["current"], "temperature_2m"
        )

        aqi_call = mock_get.call_args_list[1]
        self.assertEqual(
            aqi_call.args[0], "https://air-quality-api.open-meteo.com/v1/air-quality"
        )
        self.assertEqual(aqi_call.kwargs["params"]["current"], "us_aqi")

    @patch("services.external_api_service.requests.get")
    def test_fetch_live_weather_and_aqi_returns_none_on_timeout(self, mock_get):
        mock_get.side_effect = requests.Timeout("timed out")

        result = fetch_live_weather_and_aqi(19.076, 72.8777)

        self.assertIsNone(result)

    @patch("services.external_api_service.requests.get")
    def test_fetch_live_weather_and_aqi_returns_none_on_invalid_api_key(self, mock_get):
        mock_get.return_value = _mock_response({"error": "Unauthorized"}, status_code=401)

        result = fetch_live_weather_and_aqi(19.076, 72.8777)

        self.assertIsNone(result)

    @patch("services.external_api_service.requests.get")
    def test_fetch_live_weather_and_aqi_raises_on_missing_temperature(self, mock_get):
        mock_get.side_effect = [
            _mock_response({"current": {}}),
            _mock_response(AQI_RESPONSE),
        ]

        result = fetch_live_weather_and_aqi(19.076, 72.8777)

        self.assertIsNone(result)


class DataServiceLazyUpdateTests(TestCase):
    def setUp(self):
        cache.clear()
        self.city = City.objects.create(
            name="Mumbai",
            state="Maharashtra",
            latitude=19.076,
            longitude=72.8777,
        )
        metrics = LivabilityMetrics(
            city=self.city,
            aqi=155,
            avg_temperature=27.2,
            population_density=20634,
            literacy_rate=89.7,
            crime_rate=345,
            weather_updated_at=timezone.now(),
        )
        score_data = calculate_livability_score(metrics)
        metrics.livability_score = score_data["final_score"]
        metrics.save()
        self.metrics = metrics

    def _make_metrics_stale(self):
        LivabilityMetrics.objects.filter(pk=self.metrics.pk).update(
            weather_updated_at=timezone.now() - timedelta(hours=2)
        )
        self.metrics.refresh_from_db()

    @patch("services.data_service.get_demographic_data")
    @patch("services.data_service.fetch_live_weather_and_aqi")
    def test_get_city_refreshes_stale_metrics(self, mock_fetch, mock_demographic):
        self._make_metrics_stale()
        mock_fetch.return_value = {"avg_temperature": 30.0, "aqi": 80}
        mock_demographic.return_value = None  # Keep existing demographics

        result = get_city("Mumbai")

        mock_fetch.assert_called_once_with(19.076, 72.8777)
        self.metrics.refresh_from_db()
        self.assertEqual(self.metrics.avg_temperature, 30.0)
        self.assertEqual(self.metrics.aqi, 80)
        self.assertEqual(result["metrics"]["avg_temperature"], 30.0)
        self.assertEqual(result["metrics"]["aqi"], 80)

    @patch("services.data_service.fetch_live_weather_and_aqi")
    def test_get_city_skips_refresh_for_fresh_metrics(self, mock_fetch):
        get_city("Mumbai")

        mock_fetch.assert_not_called()

    @patch("services.data_service.fetch_live_weather_and_aqi")
    def test_get_city_keeps_existing_data_when_api_fails(self, mock_fetch):
        self._make_metrics_stale()
        original_temp = self.metrics.avg_temperature
        original_aqi = self.metrics.aqi
        mock_fetch.return_value = None

        result = get_city("Mumbai")

        self.metrics.refresh_from_db()
        self.assertEqual(self.metrics.avg_temperature, original_temp)
        self.assertEqual(self.metrics.aqi, original_aqi)
        self.assertEqual(result["metrics"]["avg_temperature"], original_temp)
        self.assertEqual(result["metrics"]["aqi"], original_aqi)

    @patch("services.data_service.fetch_live_data_for_locations")
    def test_get_comparison_data_refreshes_stale_cities(self, mock_fetch):
        second_city = City.objects.create(
            name="Pune",
            state="Maharashtra",
            latitude=18.5204,
            longitude=73.8567,
        )
        second_metrics = LivabilityMetrics(
            city=second_city,
            aqi=105,
            avg_temperature=25.6,
            population_density=5600,
            literacy_rate=91.5,
            crime_rate=280,
        )
        score_data = calculate_livability_score(second_metrics)
        second_metrics.livability_score = score_data["final_score"]
        second_metrics.save()

        self._make_metrics_stale()
        LivabilityMetrics.objects.filter(pk=second_metrics.pk).update(
            weather_updated_at=timezone.now() - timedelta(hours=2)
        )

        mock_fetch.return_value = [
            {"avg_temperature": 29.0, "aqi": 70},
            {"avg_temperature": 24.0, "aqi": 90},
        ]

        result = get_comparison_data(["Mumbai", "Pune"])

        # Both cities come from one batched request, in the order they were asked for.
        mock_fetch.assert_called_once()
        asked = mock_fetch.call_args.args[0]
        self.assertEqual(set(asked), {(19.076, 72.8777), (18.5204, 73.8567)})
        self.assertEqual(len(result), 2)
        refreshed = {city["name"]: city["metrics"] for city in result}
        self.assertEqual(refreshed["Mumbai"]["avg_temperature"], 29.0)
        self.assertEqual(refreshed["Mumbai"]["aqi"], 70)
        self.assertEqual(refreshed["Pune"]["avg_temperature"], 24.0)
        self.assertEqual(refreshed["Pune"]["aqi"], 90)

    @override_settings(METRICS_REFRESH_THRESHOLD_HOURS=1)
    @patch("services.data_service.fetch_live_weather_and_aqi")
    def test_recalculates_livability_score_after_refresh(self, mock_fetch):
        self._make_metrics_stale()
        mock_fetch.return_value = {"avg_temperature": 22.0, "aqi": 40}

        get_city("Mumbai")

        self.metrics.refresh_from_db()
        expected_score = calculate_livability_score(self.metrics)["final_score"]
        self.assertEqual(self.metrics.livability_score, expected_score)


class HealthEndpointTests(TestCase):
    @override_settings(ACCESS_CODE='s3cret')
    def test_health_needs_no_access_token(self):
        res = APIClient().get('/api/health/')

        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json(), {'status': 'ok', 'database': 'ok'})

    def test_health_reports_503_when_the_database_is_unreachable(self):
        with patch('core.views.connection') as connection:
            connection.cursor.side_effect = Exception('db down')
            res = APIClient().get('/api/health/')

        self.assertEqual(res.status_code, 503)
        self.assertEqual(res.json()['status'], 'error')
        self.assertNotIn('db down', res.content.decode())

    def test_health_works_without_a_trailing_slash(self):
        self.assertEqual(APIClient().get('/api/health').status_code, 200)
