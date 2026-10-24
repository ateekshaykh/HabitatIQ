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
# The population is that of the Census unit (the corporation, plus its outgrowth where the Census counts them as one
# town) and the area is that same unit's area from the District Census Handbook, Part A, Statement I, or from Census
# table A-01 where noted. docs/literacy_sources.csv lists the handbook page behind each city's area.
# Literacy rate = % of people aged 7 and over who can read and write (Census of India 2011, Primary Census Abstract,
# the row for the same unit as the population).
# crime_rate = IPC/BNS cognizable crimes registered per 100k (NCRB, Crime in India 2024). violent_crime_rate = serious
# violent crime per 100k: NCRB's violent-crime heads without Hurt or Grievous Hurt, which NCRB added to its 2024
# violent total. Both use NCRB's population for the city (2011 Census, urban agglomeration), so they do not match the
# Census-unit population above. crime_basis says what they were measured over: "published" (NCRB's own city rate),
# "police_unit" (the city's police commissionerate from NCRB's district-wise table, so the count is NCRB's but the
# boundary may differ slightly from the agglomeration) or "district" (the whole district, not a city rate).
# docs/literacy_sources.csv lists the Census row behind each literacy figure and the source of each crime figure.

DEMOGRAPHIC_DATA = {
    # City name (lowercase) -> {population, population_density, literacy_rate, crime_rate}
    "mumbai": {"population": 12442373, "population_density": 20634, "literacy_rate": 89.7, "crime_rate": 279.3, "violent_crime_rate": 19.7, "crime_basis": "published"},  # 12,442,373 / 603 km2 (Census unit: M Corp.; area is 157 + 446 km2 across Mumbai and Mumbai Suburban districts)
    "pune": {"population": 3124458, "population_density": 12533, "literacy_rate": 89.6, "crime_rate": 271.4, "violent_crime_rate": 38.1, "crime_basis": "published"},  # 3,124,458 / 249.29 km2 (Census unit: M Corp.)
    "nashik": {"population": 1486053, "population_density": 5735, "literacy_rate": 89.9, "crime_rate": 304.7, "violent_crime_rate": 55.6, "crime_basis": "published"},  # 1,486,053 / 259.13 km2 (Census unit: M Corp.)
    "bengaluru": {"population": 8495492, "population_density": 11471, "literacy_rate": 88.7, "crime_rate": 408.5, "violent_crime_rate": 34.3, "crime_basis": "published"},  # 8,495,492 / 740.6 km2 (Census unit: M Corp. + OG)
    "delhi": {"population": 16787941, "population_density": 11320, "literacy_rate": 86.2, "crime_rate": 1688, "violent_crime_rate": 64.6, "crime_basis": "published"},  # 16,787,941 / 1483 km2 (Census unit: the whole National Capital Territory; area from Census table A-01)
    "hyderabad": {"population": 6993262, "population_density": 7161, "literacy_rate": 82.9, "crime_rate": 348.8, "violent_crime_rate": 22.3, "crime_basis": "published"},  # 6,993,262 / 976.52 km2 (Census unit: GHMC M Corp. + OG)
    "chennai": {"population": 4646732, "population_density": 26553, "literacy_rate": 90.2, "crime_rate": 181.3, "violent_crime_rate": 9.1, "crime_basis": "published"},  # 4,646,732 / 175 km2 (Census unit: M Corp.)
    "jaipur": {"population": 3046163, "population_density": 6285, "literacy_rate": 83.3, "crime_rate": 902.8, "violent_crime_rate": 71.3, "crime_basis": "published"},  # 3,046,163 / 484.64 km2 (Census unit: M Corp.)
    "chandigarh": {"population": 1055450, "population_density": 9258, "literacy_rate": 86.1, "crime_rate": 352.9, "violent_crime_rate": 44.8, "crime_basis": "published"},  # 1,055,450 / 114.0 km2
    "ahmedabad": {"population": 5577940, "population_density": 11895, "literacy_rate": 88.3, "crime_rate": 359, "violent_crime_rate": 10.5, "crime_basis": "published"},  # 5,577,940 / 468.92 km2 (Census unit: M Corp.)
    "indore": {"population": 1964086, "population_density": 11393, "literacy_rate": 85.9, "crime_rate": 561.6, "violent_crime_rate": 65.8, "crime_basis": "published"},  # 1,964,086 / 172.39 km2 (Census unit: M Corp.)
    "kochi": {"population": 633553, "population_density": 5914, "literacy_rate": 97.3, "crime_rate": 474.2, "violent_crime_rate": 20.5, "crime_basis": "published"},  # 633,553 / 107.13 km2 (Census unit: M Corp. + OG)
    "bhopal": {"population": 1798218, "population_density": 6290, "literacy_rate": 83.5, "crime_rate": 682.5, "violent_crime_rate": 59.4, "crime_basis": "published"},  # 1,798,218 / 285.88 km2 (Census unit: M Corp.)
    "nagpur": {"population": 2405665, "population_density": 11057, "literacy_rate": 91.9, "crime_rate": 632, "violent_crime_rate": 51.6, "crime_basis": "published"},  # 2,405,665 / 217.56 km2 (Census unit: M Corp.)
    "surat": {"population": 4467797, "population_density": 13305, "literacy_rate": 87.9, "crime_rate": 245, "violent_crime_rate": 13, "crime_basis": "published"},  # 4,467,797 / 335.8 km2 (Census unit: M Corp.)
    "lucknow": {"population": 2817105, "population_density": 8077, "literacy_rate": 82.5, "crime_rate": 498.7, "violent_crime_rate": 41.5, "crime_basis": "published"},  # 2,817,105 / 348.8 km2 (Census unit: M Corp.)
    "kolkata": {"population": 4496694, "population_density": 24306, "literacy_rate": 86.3, "crime_rate": 84.1, "violent_crime_rate": 5.8, "crime_basis": "published"},  # 4,496,694 / 185 km2 (Census unit: M Corp.)
    "patna": {"population": 1684297, "population_density": 15640, "literacy_rate": 83.4, "crime_rate": 609.1, "violent_crime_rate": 69.8, "crime_basis": "published"},  # 1,684,297 / 107.69 km2 (Census unit: M Corp. + OG)
    "ranchi": {"population": 1073427, "population_density": 6130, "literacy_rate": 87.4, "crime_rate": 366.4, "violent_crime_rate": 42.1, "crime_basis": "published"},  # 1,073,427 / 175.12 km2
    "raipur": {"population": 1027264, "population_density": 6598, "literacy_rate": 85.9, "crime_rate": 525.8, "violent_crime_rate": 49.7, "crime_basis": "published"},  # 1,027,264 / 155.7 km2 (Census unit: M Corp. + OG)
    "visakhapatnam": {"population": 1728128, "population_density": 3365, "literacy_rate": 81.8, "crime_rate": 345.3, "violent_crime_rate": 18.7, "crime_basis": "published"},  # 1,728,128 / 513.61 km2
    "vijayawada": {"population": 1143232, "population_density": 6315, "literacy_rate": 81.3, "crime_rate": 444.9, "violent_crime_rate": 16.6, "crime_basis": "published"},  # 1,143,232 / 181.04 km2 (Census unit: M Corp. + OG)
    "coimbatore": {"population": 1050721, "population_density": 9950, "literacy_rate": 91.3, "crime_rate": 225.2, "violent_crime_rate": 7, "crime_basis": "published"},  # 1,050,721 / 105.6 km2
    "madurai": {"population": 1017865, "population_density": 19589, "literacy_rate": 90.9, "crime_rate": 229.4, "violent_crime_rate": 19.1, "crime_basis": "published"},  # 1,017,865 / 51.96 km2 (Census unit: M Corp.)
    "tiruchirappalli": {"population": 847387, "population_density": 5768, "literacy_rate": 91.4, "crime_rate": 197, "violent_crime_rate": 11.4, "crime_basis": "published"},  # 847,387 / 146.9 km2 (Census unit: M Corp.)
    "mysore": {"population": 920550, "population_density": 8161, "literacy_rate": 87.7, "crime_rate": 254.6, "violent_crime_rate": 21, "crime_basis": "police_unit"},  # 920,550 / 112.8 km2 (Census unit: M Corp. + OG)
    "hubli": {"population": 943788, "population_density": 4423, "literacy_rate": 86.8, "crime_rate": 192.4, "violent_crime_rate": 29.2, "crime_basis": "police_unit"},  # 943,788 / 213.4 km2 (Census unit: M Corp.)
    "jamshedpur": {"population": 677350, "population_density": 6790, "literacy_rate": 86.4, "crime_rate": 171.1, "violent_crime_rate": 18.4, "crime_basis": "published"},  # 677,350 / 99.75 km2 (Census unit: NAC + OG)
    "dhanbad": {"population": 1162472, "population_density": 5616, "literacy_rate": 79.5, "crime_rate": 222.1, "violent_crime_rate": 13.9, "crime_basis": "published"},  # 1,162,472 / 207.0 km2 (Census unit: M Corp.; area cross-checked against Census table A-01 (sub-district urban area minus the five census towns))
    "dehradun": {"population": 569578, "population_density": 7953, "literacy_rate": 88.4, "crime_rate": 233.3, "violent_crime_rate": 43.7, "crime_basis": "district"},  # 569,578 / 71.62 km2 (Census unit: M Corp.)
    "ghaziabad": {"population": 1648643, "population_density": 7494, "literacy_rate": 84.8, "crime_rate": 379.9, "violent_crime_rate": 33.5, "crime_basis": "published"},  # 1,648,643 / 220 km2 (Census unit: M Corp.)
    "faridabad": {"population": 1414050, "population_density": 6932, "literacy_rate": 83.8, "crime_rate": 671.7, "violent_crime_rate": 75, "crime_basis": "published"},  # 1,414,050 / 204.0 km2
    "meerut": {"population": 1305429, "population_density": 9197, "literacy_rate": 75.7, "crime_rate": 348.4, "violent_crime_rate": 26.3, "crime_basis": "published"},  # 1,305,429 / 141.94 km2 (Census unit: M Corp.)
    "agra": {"population": 1585704, "population_density": 13152, "literacy_rate": 73.1, "crime_rate": 462, "violent_crime_rate": 26.1, "crime_basis": "published"},  # 1,585,704 / 120.57 km2 (Census unit: M Corp.)
    "varanasi": {"population": 1198491, "population_density": 14598, "literacy_rate": 79.3, "crime_rate": 410.7, "violent_crime_rate": 17.5, "crime_basis": "published"},  # 1,198,491 / 82.1 km2 (Census unit: M Corp.)
    "prayagraj": {"population": 1168385, "population_density": 16679, "literacy_rate": 84.7, "crime_rate": 300.5, "violent_crime_rate": 19.4, "crime_basis": "published"},  # 1,168,385 / 70.05 km2 (Census unit: M Corp. + OG)
    "srinagar": {"population": 1180570, "population_density": 4238, "literacy_rate": 69.2, "crime_rate": 158.8, "violent_crime_rate": 7.6, "crime_basis": "published"},  # 1,180,570 / 278.6 km2 (Census unit: M Corp.; area cross-checked against Census table A-01 (sub-district urban area minus the cantonment and census town))
    "jammu": {"population": 576198, "population_density": 3616, "literacy_rate": 89.0, "crime_rate": 260.9, "violent_crime_rate": 18.6, "crime_basis": "district"},  # 576,198 / 159.36 km2 (Census unit: M Corp. + OG)
    "guwahati": {"population": 962334, "population_density": 4393, "literacy_rate": 91.5, "crime_rate": 674.4, "violent_crime_rate": 53.4, "crime_basis": "police_unit"},  # 962,334 / 219.06 km2 (Census unit: M Corp. + OG)
    "siliguri": {"population": 513264, "population_density": 12250, "literacy_rate": 85.9, "crime_rate": 635.5, "violent_crime_rate": 70.4, "crime_basis": "police_unit"},  # 513,264 / 41.9 km2 (Census unit: M Corp.)
    "thiruvananthapuram": {"population": 788271, "population_density": 5240, "literacy_rate": 94.8, "crime_rate": 1111.4, "violent_crime_rate": 24.1, "crime_basis": "published"},  # 788,271 / 150.43 km2 (Census unit: M Corp. + OG)
    "kozhikode": {"population": 550440, "population_density": 4419, "literacy_rate": 96.3, "crime_rate": 507.6, "violent_crime_rate": 17, "crime_basis": "published"},  # 550,440 / 124.57 km2 (Census unit: M Corp. + OG)
    "mangalore": {"population": 499487, "population_density": 3288, "literacy_rate": 93.7, "crime_rate": 337.1, "violent_crime_rate": 27.9, "crime_basis": "police_unit"},  # 499,487 / 151.9 km2 (Census unit: M Corp. + OG)
    "ludhiana": {"population": 1618879, "population_density": 10158, "literacy_rate": 85.8, "crime_rate": 237.1, "violent_crime_rate": 14.8, "crime_basis": "published"},  # 1,618,879 / 159.37 km2 (Census unit: M Corp.)
    "jalandhar": {"population": 862886, "population_density": 8507, "literacy_rate": 86.2, "crime_rate": 246.7, "violent_crime_rate": 16, "crime_basis": "police_unit"},  # 862,886 / 101.43 km2 (Census unit: M Corp.)
    "amritsar": {"population": 1132383, "population_density": 8326, "literacy_rate": 84.2, "crime_rate": 189.6, "violent_crime_rate": 15.3, "crime_basis": "published"},  # 1,132,383 / 136 km2 (Census unit: M Corp.)
    "bathinda": {"population": 285788, "population_density": 4172, "literacy_rate": 81.7, "crime_rate": 137.1, "violent_crime_rate": 13.3, "crime_basis": "district"},  # 285,788 / 68.5 km2 (Census unit: M Corp.)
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