from datetime import timedelta

from django.conf import settings
from django.core.cache import cache
from django.db.models import Q
from django.utils import timezone

from core.models import City, LivabilityMetrics
from services.external_api_service import fetch_live_data_for_locations, fetch_live_weather_and_aqi, get_demographic_data
from services.scoring_engine import calculate_crime_score, calculate_livability_score, generate_comparison_summary, suggest_alternatives


# Marks "live data not fetched yet", so a city that already had its turn in a batched request (and got None because
# the request failed) is not asked for again one by one.
_NOT_FETCHED = object()

# After a failed live fetch, wait this long before asking Open-Meteo again, so a rate limited server is not hit by
# every page view. Each server process keeps its own timer.
FETCH_COOLDOWN_SECONDS = 300
_COOLDOWN_KEY = 'open_meteo_fetch_cooldown'


def _fetch_live_single(city: City):
    """Live data for one city, unless a recent failure says to wait."""
    if cache.get(_COOLDOWN_KEY):
        return None
    live = fetch_live_weather_and_aqi(city.latitude, city.longitude)
    if live is None:
        cache.set(_COOLDOWN_KEY, True, FETCH_COOLDOWN_SECONDS)
    return live


def _prefetch_live_data(cities) -> dict:
    """
    Fetch live weather and air quality for every city that needs it, in one batched request.

    Returns {city id: live data or None}. Looking cities up one by one made ninety-odd requests in a burst, which got
    the server rate limited, so the multi-city views use this instead.
    """
    needing = []
    for city in cities:
        metrics = getattr(city, 'metrics', None)
        if metrics is None or _needs_initial_data(metrics) or _is_metrics_stale(metrics):
            needing.append(city)
    if not needing:
        return {}
    if cache.get(_COOLDOWN_KEY):
        # A recent attempt failed: do not ask again yet, and do not fall back to one request per city.
        return {city.id: None for city in needing}
    results = fetch_live_data_for_locations([(c.latitude, c.longitude) for c in needing])
    if not any(results):
        cache.set(_COOLDOWN_KEY, True, FETCH_COOLDOWN_SECONDS)
    return {city.id: live for city, live in zip(needing, results)}


def get_all_cities() -> list[dict]:
    """Get all cities with basic info (score only).
    
    Uses cached data when available - only fetches fresh data if metrics
    are missing or stale (older than threshold). This significantly improves
    initial load performance.
    """
    # Use select_related to avoid N+1 queries - fetch cities with their metrics
    cities = list(City.objects.all().select_related('metrics'))
    
    # Only refresh metrics that are missing or stale, with a single batched request for all of them
    live = _prefetch_live_data(cities)
    for city in cities:
        metrics = getattr(city, 'metrics', None)
        if metrics is None:
            _refresh_metrics_if_needed(city, live.get(city.id, _NOT_FETCHED))
        elif _needs_initial_data(metrics) or _is_metrics_stale(metrics):
            # Only refresh if really needed, not every time
            try:
                _refresh_metrics_if_needed(city, live.get(city.id, _NOT_FETCHED))
            except Exception:
                # If refresh fails, use existing data
                pass
    
    # Re-fetch after potential updates
    cities = City.objects.all().select_related('metrics')
    return [_format_city_basic(c) for c in cities]


def search_cities(query: str) -> list[dict]:
    """Search cities by name or state.
    
    Uses cached data when available for better performance.
    """
    cities = list(City.objects.filter(
        Q(name__icontains=query) | Q(state__icontains=query)
    ).select_related('metrics'))
    
    # Only refresh metrics that are missing
    for city in cities:
        metrics = getattr(city, 'metrics', None)
        if metrics and _needs_initial_data(metrics):
            try:
                _refresh_metrics_if_needed(city)
            except Exception:
                pass
    
    # Re-fetch after potential updates
    cities = City.objects.filter(
        Q(name__icontains=query) | Q(state__icontains=query)
    ).select_related('metrics')
    return [_format_city_basic(c) for c in cities]





def get_city(name: str) -> dict:
    """Get city details with metrics, fetching from APIs if needed."""
    try:
        city = City.objects.select_related('metrics').get(name__iexact=name)
        _refresh_metrics_if_needed(city)
        city.metrics.refresh_from_db()
        return _format_city_detail(city)
    except City.DoesNotExist:
        return None


def get_comparison_data(city_names: list[str]) -> list[dict]:
    """Get comparison data for multiple cities."""
    cities = list(City.objects.filter(name__in=city_names).select_related('metrics'))
    live = _prefetch_live_data(cities)
    for city in cities:
        try:
            _refresh_metrics_if_needed(city, live.get(city.id, _NOT_FETCHED))
            city.metrics.refresh_from_db()
        except Exception as e:
            # Log error but continue with existing data
            import logging
            logging.warning(f"Failed to refresh metrics for {city.name}: {e}")
    return [_format_city_detail(c) for c in cities]


def get_top_cities(metric: str = 'livability_score', limit: int = 5) -> list[dict]:
    """Get top cities sorted by a specific metric."""
    import logging
    try:
        if metric == 'crime_rate':
            # Safest first, by the same crime score the livability score uses (reported crime and serious violent crime).
            cities = sorted(City.objects.all().select_related('metrics'), key=_crime_points, reverse=True)[:limit]
        else:
            order_field = f"-metrics__{metric}" if metric in ['livability_score', 'literacy_rate'] else f"metrics__{metric}"
            if metric == 'aqi':
                order_field = f"metrics__{metric}"  # Lower is better
            cities = list(City.objects.all().select_related('metrics').order_by(order_field)[:limit])
        live = _prefetch_live_data(cities)
        
        # Refresh metrics if needed (with error handling)
        for city in cities:
            try:
                _refresh_metrics_if_needed(city, live.get(city.id, _NOT_FETCHED))
            except Exception as e:
                logging.warning(f"Failed to refresh metrics for {city.name}: {e}")
        
        return [_format_city_detail(c) for c in cities]
    except Exception as e:
        logging.error(f"Error getting top cities: {e}")
        return []


def _crime_points(city: City) -> float:
    """The city's crime score from the embedded data, so ranking does not wait for its metrics row to exist."""
    data = get_demographic_data(city.name)
    if data:
        return calculate_crime_score(data["crime_rate"], data["violent_crime_rate"])
    metrics = getattr(city, 'metrics', None)
    if metrics is not None and metrics.crime_rate:
        return calculate_crime_score(metrics.crime_rate, metrics.violent_crime_rate)
    return -1.0


def get_cities_by_criteria(criteria: dict) -> list[dict]:
    """Get cities matching specific criteria (placeholder)."""
    cities = City.objects.all().select_related('metrics')
    return [_format_city_detail(c) for c in cities]


def _is_metrics_stale(metrics: LivabilityMetrics) -> bool:
    """Check if weather/AQI data needs refresh (1 hour threshold)."""
    # Values that were never fetched live (the fallback defaults) always count as stale, so they are retried.
    if metrics.weather_updated_at is None:
        return True
    threshold = timedelta(hours=settings.METRICS_REFRESH_THRESHOLD_HOURS)
    return timezone.now() - metrics.weather_updated_at > threshold


def _needs_initial_data(metrics: LivabilityMetrics) -> bool:
    """Check if metrics need to be fetched for the first time."""
    # If all values are at defaults or zero, need to fetch
    return (
        metrics.aqi is None or metrics.aqi == 0 or
        metrics.population_density is None or metrics.population_density == 0 or
        metrics.literacy_rate is None or metrics.literacy_rate == 0 or
        metrics.crime_rate is None or metrics.crime_rate == 0
    )


def _refresh_metrics_if_needed(city: City, live=_NOT_FETCHED) -> None:
    """
    Fetch metrics from APIs if needed.
    
    First request triggers:
    1. Demographic data (population, literacy, crime) from embedded Census/NCRB data
    2. Live weather & AQI from Open-Meteo
    
    Subsequent requests refresh weather/AQI if stale (>1 hour).
    Demographic data remains stable (Census data doesn't change frequently).
    """
    from django.db import IntegrityError
    import logging
    
    # Get or create metrics - handle race condition where multiple requests might try to create
    try:
        metrics, created = LivabilityMetrics.objects.get_or_create(
            city=city,
            defaults={
                'aqi': 0,
                'avg_temperature': 0,
                'population_density': 0,
                'literacy_rate': 0,
                'crime_rate': 0,
                'livability_score': 0,
            }
        )
    except IntegrityError:
        # Race condition - another request created it first, just fetch the existing one
        metrics = LivabilityMetrics.objects.get(city=city)
        created = False
    
    # If new, fetch all metrics
    if created:
        _fetch_all_metrics(city, metrics, live)
        return
    
    # Check if we have valid data (not default/zero values) - if not, fetch it
    if _needs_initial_data(metrics):
        try:
            _fetch_all_metrics(city, metrics, live)
        except Exception as e:
            logging.warning(f"Failed to fetch initial metrics for {city.name}: {e}")
        return
    
    # Rows saved before a correction to the embedded demographic data pick up the new figures here
    demographics_changed = _sync_demographics(city, metrics)

    # If stale, refresh weather/AQI only - the demographic figures come from the embedded data above
    if _is_metrics_stale(metrics):
        try:
            _refresh_weather_only(city, metrics, live)
        except Exception as e:
            logging.warning(f"Failed to refresh weather for {city.name}: {e}")
        return

    if demographics_changed:
        score_data = calculate_livability_score(metrics)
        metrics.livability_score = score_data["final_score"]
        metrics.save()


DEMOGRAPHIC_FIELDS = ("population", "population_density", "literacy_rate", "crime_rate", "violent_crime_rate", "crime_basis")


def _sync_demographics(city: City, metrics: LivabilityMetrics) -> bool:
    """
    Copy the embedded Census/NCRB figures onto a saved row when they differ, so a correction to the embedded data
    reaches cities that already have metrics. Cities outside the dataset keep what they have.

    Changes the row in memory only; returns True when something changed, for the caller to save.
    """
    demographic_data = get_demographic_data(city.name)
    if not demographic_data:
        return False
    changed = False
    for field in DEMOGRAPHIC_FIELDS:
        if getattr(metrics, field) != demographic_data[field]:
            setattr(metrics, field, demographic_data[field])
            changed = True
    return changed


def _refresh_weather_only(city: City, metrics: LivabilityMetrics, live=_NOT_FETCHED) -> None:
    """Refresh only weather/AQI, preserving demographic data."""
    # Use the batched result when there is one, otherwise ask Open-Meteo for this city alone
    live_data = _fetch_live_single(city) if live is _NOT_FETCHED else live
    
    if live_data is not None:
        metrics.aqi = live_data["aqi"]
        metrics.avg_temperature = live_data["avg_temperature"]
        metrics.weather_updated_at = timezone.now()
    # If API fails, keep existing values
    
    # Recalculate score
    score_data = calculate_livability_score(metrics)
    metrics.livability_score = score_data["final_score"]
    metrics.save()


def _fetch_all_metrics(city: City, metrics: LivabilityMetrics, live=_NOT_FETCHED) -> None:
    """Fetch all metrics from available sources."""
    
    # Check if we already have valid demographic data
    has_valid_demographics = (
        metrics.population_density and metrics.population_density > 0 and
        metrics.literacy_rate and metrics.literacy_rate > 0 and
        metrics.crime_rate and metrics.crime_rate > 0
    )
    
    # Only fetch demographic data if not already present
    if not has_valid_demographics:
        demographic_data = get_demographic_data(city.name)
        
        if demographic_data:
            metrics.population_density = demographic_data["population_density"]
            metrics.population = demographic_data.get("population")
            metrics.literacy_rate = demographic_data["literacy_rate"]
            metrics.crime_rate = demographic_data["crime_rate"]
            metrics.violent_crime_rate = demographic_data["violent_crime_rate"]
            metrics.crime_basis = demographic_data["crime_basis"]
        else:
            # Use default values if city not found in dataset
            metrics.population_density = 5000  # Default moderate
            metrics.literacy_rate = 75.0  # Default average
            metrics.crime_rate = 400  # Default moderate
    
    # Use the batched result when there is one, otherwise ask Open-Meteo for this city alone
    live_data = _fetch_live_single(city) if live is _NOT_FETCHED else live
    
    if live_data is not None:
        metrics.aqi = live_data["aqi"]
        metrics.avg_temperature = live_data["avg_temperature"]
        metrics.weather_updated_at = timezone.now()
    else:
        # Use defaults if API fails - but prefer existing values
        if not metrics.aqi or metrics.aqi == 0:
            metrics.aqi = 100  # Moderate
        if not metrics.avg_temperature or metrics.avg_temperature == 0:
            metrics.avg_temperature = 25.0  # Comfortable
    
    # Calculate livability score
    score_data = calculate_livability_score(metrics)
    metrics.livability_score = score_data["final_score"]
    metrics.save()


def _format_city_basic(city: City) -> dict:
    """Format basic city info for list views."""
    metrics = city.metrics
    return {
        "id": city.id,
        "name": city.name,
        "state": city.state,
        "latitude": city.latitude,
        "longitude": city.longitude,
        "livability_score": metrics.livability_score
    }


def _format_city_detail(city: City) -> dict:
    """Format detailed city info with metrics and score breakdown."""
    metrics = city.metrics
    score_data = calculate_livability_score(metrics)
    
    return {
        "id": city.id,
        "name": city.name,
        "state": city.state,
        "latitude": city.latitude,
        "longitude": city.longitude,
        "metrics": {
            "aqi": metrics.aqi,
            "avg_temperature": metrics.avg_temperature,
            "population": metrics.population,
            "population_density": metrics.population_density,
            "literacy_rate": metrics.literacy_rate,
            "crime_rate": metrics.crime_rate,
            "violent_crime_rate": metrics.violent_crime_rate,
            "crime_basis": metrics.crime_basis,
            "livability_score": metrics.livability_score,
            "weather_updated_at": metrics.weather_updated_at.isoformat() if metrics.weather_updated_at else None,
        },
        "score_breakdown": score_data["breakdown"],
        "classification": score_data.get("classification", "Average"),
        "ai_explanation": _generate_explanation(city.name, metrics, score_data)
    }


def _generate_explanation(city_name: str, metrics, score_data: dict) -> str:
    """Generate human-readable explanation of the score."""
    breakdown = score_data["breakdown"]
    strengths = breakdown.get("strengths", [])
    weaknesses = breakdown.get("weaknesses", [])
    
    explanation = f"{city_name} has a livability score of {metrics.livability_score}/100. "
    
    if strengths:
        explanation += f"Strengths include {', '.join(strengths)}. "
    else:
        explanation += "No particular strengths identified. "
    
    if weaknesses:
        explanation += f"Areas for improvement include {', '.join(weaknesses)}."
    else:
        explanation += "No major weaknesses identified."
    
    return explanation