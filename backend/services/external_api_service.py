import logging
import time

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


class ExternalAPIError(Exception):
    """Raised when an external API call fails or returns unusable data."""

    def __init__(self, message: str, status_code: int | None = None, retry_after: float | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.retry_after = retry_after


# =============================================================================
# EMBEDDED DEMOGRAPHIC DATA (Census 2011 & NCRB)
# =============================================================================
# Based on Census of India 2011 and NCRB crime statistics
# Population = 2011 Census count for the city (municipal limits; Delhi is the whole National Capital Territory).
# Population density = that population divided by the municipal area in km2, so the two always agree.
# Literacy rate = % of people aged 7 and over who can read and write (Census of India 2011, Primary Census Abstract,
# the row for the same municipal limits as the population). Crime rate = per 100k.
# Cities with population None have no verified municipal area yet: they keep their earlier density and show no
# population until the area is confirmed.

DEMOGRAPHIC_DATA = {
    # City name (lowercase) -> {population, population_density, literacy_rate, crime_rate}
    "mumbai": {"population": 12442373, "population_density": 20620, "literacy_rate": 89.7, "crime_rate": 345},  # 12,442,373 / 603.4 km2
    "pune": {"population": 3124458, "population_density": 12807, "literacy_rate": 89.6, "crime_rate": 280},  # 3,124,458 / 243.96 km2
    "nashik": {"population": 1486053, "population_density": 5566, "literacy_rate": 89.9, "crime_rate": 210},  # 1,486,053 / 267.0 km2
    "bengaluru": {"population": 8443675, "population_density": 11395, "literacy_rate": 88.5, "crime_rate": 390},  # 8,443,675 / 741.0 km2
    "delhi": {"population": 16787941, "population_density": 11313, "literacy_rate": 86.2, "crime_rate": 1050},  # 16,787,941 / 1484.0 km2
    "hyderabad": {"population": 6809970, "population_density": 10477, "literacy_rate": 83.2, "crime_rate": 420},  # 6,809,970 / 650.0 km2
    "chennai": {"population": 6748026, "population_density": 15840, "literacy_rate": 90.3, "crime_rate": 310},  # 6,748,026 / 426.0 km2
    "jaipur": {"population": 3046163, "population_density": 6285, "literacy_rate": 83.3, "crime_rate": 520},  # 3,046,163 / 484.64 km2
    "chandigarh": {"population": 1055450, "population_density": 9258, "literacy_rate": 86.1, "crime_rate": 380},  # 1,055,450 / 114.0 km2
    "ahmedabad": {"population": 5577940, "population_density": 11045, "literacy_rate": 88.3, "crime_rate": 290},  # 5,577,940 / 505.0 km2
    "indore": {"population": 1964086, "population_density": 7301, "literacy_rate": 85.9, "crime_rate": 240},  # 1,964,086 / 269.0 km2
    "kochi": {"population": 677381, "population_density": 7139, "literacy_rate": 97.4, "crime_rate": 475},  # 677,381 / 94.88 km2
    "bhopal": {"population": 1798218, "population_density": 3884, "literacy_rate": 83.5, "crime_rate": 680},  # 1,798,218 / 463.0 km2
    "nagpur": {"population": 2405421, "population_density": 11052, "literacy_rate": 91.9, "crime_rate": 350},  # 2,405,421 / 217.65 km2
    "surat": {"population": 4467797, "population_density": 13683, "literacy_rate": 87.9, "crime_rate": 160},  # 4,467,797 / 326.51 km2
    "lucknow": {"population": 2817105, "population_density": 7008, "literacy_rate": 82.5, "crime_rate": 598},  # 2,817,105 / 402.0 km2
    "kolkata": {"population": 4496694, "population_density": 21820, "literacy_rate": 86.3, "crime_rate": 523},  # 4,496,694 / 206.08 km2
    "patna": {"population": 1684222, "population_density": 15421, "literacy_rate": 83.4, "crime_rate": 892},  # 1,684,222 / 109.218 km2
    "ranchi": {"population": 1073427, "population_density": 6130, "literacy_rate": 87.4, "crime_rate": 234},  # 1,073,427 / 175.12 km2
    "raipur": {"population": None, "population_density": 4100, "literacy_rate": 86.0, "crime_rate": 412},  # held: municipal area not verified yet, earlier density kept
    "visakhapatnam": {"population": 1728128, "population_density": 3365, "literacy_rate": 81.8, "crime_rate": 267},  # 1,728,128 / 513.61 km2
    "vijayawada": {"population": 1034358, "population_density": 16716, "literacy_rate": 81.2, "crime_rate": 298},  # 1,034,358 / 61.88 km2
    "coimbatore": {"population": 1050721, "population_density": 9950, "literacy_rate": 91.3, "crime_rate": 189},  # 1,050,721 / 105.6 km2
    "madurai": {"population": 1017865, "population_density": 6879, "literacy_rate": 90.9, "crime_rate": 234},  # 1,017,865 / 147.97 km2
    "tiruchirappalli": {"population": 847387, "population_density": 5067, "literacy_rate": 91.4, "crime_rate": 178},  # 847,387 / 167.23 km2
    "mysore": {"population": 920550, "population_density": 3219, "literacy_rate": 87.2, "crime_rate": 145},  # 920,550 / 286.0 km2
    "hubli": {"population": 943788, "population_density": 4665, "literacy_rate": 86.8, "crime_rate": 189},  # 943,788 / 202.3 km2
    "jamshedpur": {"population": None, "population_density": 2100, "literacy_rate": 86.9, "crime_rate": 267},  # held: municipal area not verified yet, earlier density kept
    "dhanbad": {"population": 1162472, "population_density": 4227, "literacy_rate": 79.5, "crime_rate": 298},  # 1,162,472 / 275.0 km2
    "dehradun": {"population": 569578, "population_density": 8817, "literacy_rate": 88.4, "crime_rate": 178},  # 569,578 / 64.6 km2
    "ghaziabad": {"population": 1648643, "population_density": 7851, "literacy_rate": 84.8, "crime_rate": 412},  # 1,648,643 / 210.0 km2
    "faridabad": {"population": 1414050, "population_density": 6932, "literacy_rate": 83.8, "crime_rate": 389},  # 1,414,050 / 204.0 km2
    "meerut": {"population": 1305429, "population_density": 9200, "literacy_rate": 75.7, "crime_rate": 445},  # 1,305,429 / 141.89 km2
    "agra": {"population": 1585704, "population_density": 13105, "literacy_rate": 73.1, "crime_rate": 398},  # 1,585,704 / 121.0 km2
    "varanasi": {"population": 1198491, "population_density": 14616, "literacy_rate": 79.3, "crime_rate": 356},  # 1,198,491 / 82.0 km2
    "prayagraj": {"population": None, "population_density": 2800, "literacy_rate": 84.8, "crime_rate": 423},  # held: municipal area not verified yet, earlier density kept
    "srinagar": {"population": 1180570, "population_density": 4016, "literacy_rate": 69.2, "crime_rate": 289},  # 1,180,570 / 294.0 km2
    "jammu": {"population": None, "population_density": 3500, "literacy_rate": 90.1, "crime_rate": 234},  # held: municipal area not verified yet, earlier density kept
    "guwahati": {"population": 962334, "population_density": 4439, "literacy_rate": 91.5, "crime_rate": 312},  # 962,334 / 216.79 km2
    "siliguri": {"population": None, "population_density": 3200, "literacy_rate": 85.9, "crime_rate": 267},  # held: municipal area not verified yet, earlier density kept
    "thiruvananthapuram": {"population": 957730, "population_density": 4457, "literacy_rate": 95.1, "crime_rate": 145},  # 957,730 / 214.86 km2
    "kozhikode": {"population": 609224, "population_density": 5138, "literacy_rate": 96.5, "crime_rate": 178},  # 609,224 / 118.58 km2
    "mangalore": {"population": None, "population_density": 4800, "literacy_rate": 93.7, "crime_rate": 156},  # held: municipal area not verified yet, earlier density kept
    "ludhiana": {"population": 1618879, "population_density": 5222, "literacy_rate": 85.8, "crime_rate": 278},  # 1,618,879 / 310.0 km2
    "jalandhar": {"population": 868929, "population_density": 7556, "literacy_rate": 86.2, "crime_rate": 234},  # 868,929 / 115.0 km2
    "amritsar": {"population": 1159227, "population_density": 8340, "literacy_rate": 83.8, "crime_rate": 312},  # 1,159,227 / 139.0 km2
    "bathinda": {"population": None, "population_density": 3800, "literacy_rate": 81.7, "crime_rate": 189},  # held: municipal area not verified yet, earlier density kept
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
        return _fetch_fallback(lat, lon)

    logger.info("Live data for (%s, %s) from Open-Meteo", lat, lon)
    return {
        "avg_temperature": temperature,
        "aqi": aqi,
    }


# =============================================================================
# FALLBACK SOURCE (WAQI / aqicn.org, needs a free token in AQI_API_KEY)
# =============================================================================

def _fetch_fallback(lat: float, lon: float) -> dict | None:
    """
    Temperature and US AQI from the nearest WAQI station, for when Open-Meteo refused.

    Returns None when no token is set, the request fails, or the station reports no temperature or AQI.
    """
    if not settings.AQI_API_KEY:
        return None
    try:
        response = _get(f"{settings.WAQI_API_URL}/feed/geo:{lat};{lon}/", params={"token": settings.AQI_API_KEY})
        if not isinstance(response, dict) or response.get("status") != "ok":
            detail = response.get("data") if isinstance(response, dict) else response
            raise ExternalAPIError(f"WAQI refused the request ({str(detail)[:100]})")
        data = response["data"]
        aqi = data["aqi"]
        temperature = data["iaqi"]["t"]["v"]
        # A station without a reading reports "-" instead of a number.
        result = {"avg_temperature": round(float(temperature), 1), "aqi": int(round(float(aqi)))}
        logger.info("Live data for (%s, %s) from WAQI fallback", lat, lon)
        return result
    except ExternalAPIError as exc:
        logger.warning("WAQI fallback failed for (%s, %s): %s", lat, lon, exc)
    except (KeyError, TypeError, ValueError):
        logger.warning("WAQI fallback for (%s, %s) had no temperature or AQI reading", lat, lon)
    return None


# Open-Meteo accepts comma separated coordinates, so the whole city list is two requests instead of ninety-four.
# Asking for every city one by one is what got the server rate limited (HTTP 429) and left cities on default values.
BULK_CHUNK_SIZE = 50


def fetch_live_data_for_locations(locations: list[tuple[float, float]]) -> list[dict | None]:
    """
    Live temperature and US AQI for many places, two requests per 50 places.

    Returns one entry per location, in order: a dict like ``fetch_live_weather_and_aqi`` or None where the data could
    not be fetched, so callers keep the existing values for those places.
    """
    results: list[dict | None] = [None] * len(locations)
    for start in range(0, len(locations), BULK_CHUNK_SIZE):
        chunk = locations[start:start + BULK_CHUNK_SIZE]
        try:
            temperatures = _fetch_many(settings.OPEN_METEO_WEATHER_URL, "temperature_2m", chunk)
            aqis = _fetch_many(settings.OPEN_METEO_AQI_URL, "us_aqi", chunk)
        except ExternalAPIError as exc:
            logger.warning("Open-Meteo bulk fetch failed for %d places: %s", len(chunk), exc)
            continue
        for offset, (temperature, aqi) in enumerate(zip(temperatures, aqis)):
            if temperature is None or aqi is None:
                continue
            results[start + offset] = {
                "avg_temperature": round(float(temperature), 1),
                "aqi": int(round(float(aqi))),
            }

    from_open_meteo = sum(result is not None for result in results)
    if settings.AQI_API_KEY:
        for index, location in enumerate(locations):
            if results[index] is None:
                results[index] = _fetch_fallback(*location)
    from_waqi = sum(result is not None for result in results) - from_open_meteo
    logger.info(
        "Live data for %d places: %d from Open-Meteo, %d from WAQI fallback, %d unavailable",
        len(locations), from_open_meteo, from_waqi, len(locations) - from_open_meteo - from_waqi,
    )
    return results


def _fetch_many(url: str, variable: str, locations: list[tuple[float, float]]) -> list:
    """One current value per location for ``variable``. Open-Meteo answers one place with an object, several with a list."""
    response = _get(
        url,
        params={
            "latitude": ",".join(str(lat) for lat, _lon in locations),
            "longitude": ",".join(str(lon) for _lat, lon in locations),
            "current": variable,
        },
    )
    items = response if isinstance(response, list) else [response]
    if len(items) != len(locations):
        raise ExternalAPIError(f"Expected {len(locations)} places in the {variable} response, got {len(items)}")
    try:
        return [item["current"][variable] for item in items]
    except (KeyError, TypeError) as exc:
        raise ExternalAPIError(f"Response missing {variable}") from exc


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


MAX_RATE_LIMIT_WAIT = 3.0


def _error_reason(response) -> str:
    """Open-Meteo explains a refusal in its JSON body ("Hourly API request limit exceeded"); keep that for the log."""
    try:
        reason = response.json().get("reason")
    except (AttributeError, ValueError, TypeError):
        return ""
    return str(reason)[:200] if reason else ""


def _get(url: str, params: dict, _retry_on_rate_limit: bool = True):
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
            raise ExternalAPIError("Invalid or unauthorized API key", status_code=status_code) from exc
        if status_code == 429 and _retry_on_rate_limit:
            # Rate limited: wait the time the server asks for (a few seconds at most) and try once more.
            try:
                wait = float(exc.response.headers.get("Retry-After", 1))
            except (TypeError, ValueError):
                wait = 1.0
            time.sleep(min(max(wait, 0.0), MAX_RATE_LIMIT_WAIT))
            return _get(url, params, _retry_on_rate_limit=False)
        reason = _error_reason(exc.response)
        message = f"HTTP error {status_code}" + (f" ({reason})" if reason else "")
        raise ExternalAPIError(message, status_code=status_code if isinstance(status_code, int) else None) from exc
    except requests.RequestException as exc:
        raise ExternalAPIError("Network request failed") from exc
    except ValueError as exc:
        raise ExternalAPIError("Invalid JSON response") from exc