import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


class ExternalAPIError(Exception):
    """Raised when an external API call fails or returns unusable data."""


# =============================================================================
# EMBEDDED DEMOGRAPHIC DATA (Census 2011 & NCRB)
# =============================================================================
# Based on Census of India 2011 and NCRB crime statistics
# Population density = population per sq km, Literacy rate = %, Crime rate = per 100k

DEMOGRAPHIC_DATA = {
    # City name (lowercase) -> {population_density, literacy_rate, crime_rate}
    "mumbai": {"population_density": 20634, "literacy_rate": 89.7, "crime_rate": 345},
    "pune": {"population_density": 5600, "literacy_rate": 91.5, "crime_rate": 280},
    "nashik": {"population_density": 1800, "literacy_rate": 84.3, "crime_rate": 210},
    "bengaluru": {"population_density": 4381, "literacy_rate": 88.5, "crime_rate": 390},
    "delhi": {"population_density": 11320, "literacy_rate": 86.2, "crime_rate": 1050},
    "hyderabad": {"population_density": 18480, "literacy_rate": 83.2, "crime_rate": 420},
    "chennai": {"population_density": 26553, "literacy_rate": 90.3, "crime_rate": 310},
    "jaipur": {"population_density": 6500, "literacy_rate": 76.4, "crime_rate": 520},
    "chandigarh": {"population_density": 9252, "literacy_rate": 86.1, "crime_rate": 380},
    "ahmedabad": {"population_density": 12000, "literacy_rate": 86.7, "crime_rate": 290},
    "indore": {"population_density": 3600, "literacy_rate": 87.4, "crime_rate": 240},
    "kochi": {"population_density": 6340, "literacy_rate": 93.7, "crime_rate": 475},
    "bhopal": {"population_density": 2800, "literacy_rate": 80.4, "crime_rate": 680},
    "nagpur": {"population_density": 4100, "literacy_rate": 91.9, "crime_rate": 350},
    "surat": {"population_density": 13680, "literacy_rate": 88.6, "crime_rate": 160},
    "lucknow": {"population_density": 1815, "literacy_rate": 79.3, "crime_rate": 598},
    "kolkata": {"population_density": 24490, "literacy_rate": 86.3, "crime_rate": 523},
    "patna": {"population_density": 1803, "literacy_rate": 72.5, "crime_rate": 892},
    "ranchi": {"population_density": 2299, "literacy_rate": 74.8, "crime_rate": 234},
    "raipur": {"population_density": 4100, "literacy_rate": 75.6, "crime_rate": 412},
    "visakhapatnam": {"population_density": 3800, "literacy_rate": 81.8, "crime_rate": 267},
    "vijayawada": {"population_density": 7800, "literacy_rate": 78.5, "crime_rate": 298},
    "coimbatore": {"population_density": 6900, "literacy_rate": 84.2, "crime_rate": 189},
    "madurai": {"population_density": 5400, "literacy_rate": 83.1, "crime_rate": 234},
    "tiruchirappalli": {"population_density": 5200, "literacy_rate": 85.4, "crime_rate": 178},
    "mysore": {"population_density": 4900, "literacy_rate": 87.2, "crime_rate": 145},
    "hubli": {"population_density": 3200, "literacy_rate": 82.4, "crime_rate": 189},
    "jamshedpur": {"population_density": 2100, "literacy_rate": 78.9, "crime_rate": 267},
    "dhanbad": {"population_density": 1800, "literacy_rate": 72.1, "crime_rate": 298},
    "dehradun": {"population_density": 5500, "literacy_rate": 84.5, "crime_rate": 178},
    "ghaziabad": {"population_density": 9800, "literacy_rate": 72.8, "crime_rate": 412},
    "faridabad": {"population_density": 8500, "literacy_rate": 71.2, "crime_rate": 389},
    "meerut": {"population_density": 6100, "literacy_rate": 70.5, "crime_rate": 445},
    "agra": {"population_density": 3800, "literacy_rate": 67.8, "crime_rate": 398},
    "varanasi": {"population_density": 2400, "literacy_rate": 72.3, "crime_rate": 356},
    "prayagraj": {"population_density": 2800, "literacy_rate": 69.5, "crime_rate": 423},
    "srinagar": {"population_density": 4200, "literacy_rate": 68.2, "crime_rate": 289},
    "jammu": {"population_density": 3500, "literacy_rate": 75.8, "crime_rate": 234},
    "guwahati": {"population_density": 4100, "literacy_rate": 82.6, "crime_rate": 312},
    "siliguri": {"population_density": 3200, "literacy_rate": 78.4, "crime_rate": 267},
    "thiruvananthapuram": {"population_density": 4500, "literacy_rate": 93.2, "crime_rate": 145},
    "kozhikode": {"population_density": 5100, "literacy_rate": 91.8, "crime_rate": 178},
    " Mangalore": {"population_density": 4800, "literacy_rate": 89.5, "crime_rate": 156},
    "mangalore": {"population_density": 4800, "literacy_rate": 89.5, "crime_rate": 156},
    "ludhiana": {"population_density": 5900, "literacy_rate": 78.2, "crime_rate": 278},
    "jalandhar": {"population_density": 4700, "literacy_rate": 79.8, "crime_rate": 234},
    "amritsar": {"population_density": 4500, "literacy_rate": 76.5, "crime_rate": 312},
    "bathinda": {"population_density": 3800, "literacy_rate": 71.2, "crime_rate": 189},
}


def get_demographic_data(city_name: str) -> dict | None:
    """
    Get demographic data (population density, literacy rate, crime rate) for a city.
    Uses embedded Census 2011 and NCRB data.
    
    Returns dict with population_density, literacy_rate, crime_rate or None if not found.
    """
    key = city_name.lower().strip()
    return DEMOGRAPHIC_DATA.get(key)


# =============================================================================
# LIVE WEATHER & AQI DATA (Open-Meteo)
# =============================================================================

def fetch_live_weather_and_aqi(lat: float, lon: float) -> dict | None:
    """
    Fetch current temperature and US AQI from Open-Meteo.

    Returns a dict with ``avg_temperature`` (float) and ``aqi`` (int),
    or None when the request fails so callers can keep existing data.
    """
    try:
        temperature = _fetch_current_temperature(lat, lon)
        aqi = _fetch_current_aqi(lat, lon)
    except ExternalAPIError as exc:
        logger.warning("Open-Meteo fetch failed for (%s, %s): %s", lat, lon, exc)
        return None

    return {
        "avg_temperature": temperature,
        "aqi": aqi,
    }


def _fetch_current_temperature(lat: float, lon: float) -> float:
    response = _get(
        settings.OPEN_METEO_WEATHER_URL,
        params={
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m",
        },
    )

    try:
        temperature = response["current"]["temperature_2m"]
    except (KeyError, TypeError) as exc:
        raise ExternalAPIError("Weather response missing temperature_2m") from exc

    if temperature is None:
        raise ExternalAPIError("Weather response returned null temperature")

    return round(float(temperature), 1)


def _fetch_current_aqi(lat: float, lon: float) -> int:
    response = _get(
        settings.OPEN_METEO_AQI_URL,
        params={
            "latitude": lat,
            "longitude": lon,
            "current": "us_aqi",
        },
    )

    try:
        aqi = response["current"]["us_aqi"]
    except (KeyError, TypeError) as exc:
        raise ExternalAPIError("Air quality response missing us_aqi") from exc

    if aqi is None:
        raise ExternalAPIError("Air quality response returned null us_aqi")

    return int(round(float(aqi)))


def _get(url: str, params: dict) -> dict:
    try:
        response = requests.get(
            url,
            params=params,
            timeout=settings.EXTERNAL_API_TIMEOUT,
        )
        response.raise_for_status()
        return response.json()
    except requests.Timeout as exc:
        raise ExternalAPIError("Request timed out") from exc
    except requests.HTTPError as exc:
        status_code = exc.response.status_code if exc.response is not None else "unknown"
        if status_code in (401, 403):
            raise ExternalAPIError("Invalid or unauthorized API key") from exc
        raise ExternalAPIError(f"HTTP error {status_code}") from exc
    except requests.RequestException as exc:
        raise ExternalAPIError("Network request failed") from exc
    except ValueError as exc:
        raise ExternalAPIError("Invalid JSON response") from exc