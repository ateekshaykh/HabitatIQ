"""
Livability Scoring Engine

Implements the scoring rules as specified:
- Air Quality Index: 30% weight
- Crime: 25% weight (half registered crime, half serious violent crime)
- Literacy Rate: 20% weight
- Average Temperature: 15% weight
- Population Density: 10% weight

Each parameter earns points out of its weight. The points change smoothly with the value: they follow a straight
line between a few anchor points (one per former scoring band), so a tiny change in a value never makes the score
jump. Points are rounded to one decimal and the final score is the sum, rounded to a whole number.
"""

import math

from django.conf import settings


# =============================================================================
# INDIVIDUAL PARAMETER SCORING (Out of max points)
# =============================================================================
#
# Anchors are (value, points) pairs. Between two anchors the points follow a straight line; beyond the first and
# last anchor they stay flat. Each anchor sits in the middle of one of the original scoring bands and carries that
# band's points, so the average score over a band is unchanged; only the sudden jumps at band edges are gone.

AQI_ANCHORS = [(25, 30), (75, 25), (125, 18), (175, 10), (250, 0)]

# Crime is scored against NCRB's own yardstick: the pooled rate of its metropolitan cities in Crime in India 2024
# (the 19 mega cities and the 34 other metropolitan cities, 2011 Census populations). A city at that average earns 15 of
# the 25 points, and the other levels are fixed multiples of it. When a new NCRB edition is loaded, recompute both
# averages (total cases over total population, in lakhs) and change the two constants below; the anchors follow.
#   Registered crime: IPC/BNS cognizable crimes, 791,451 cases over 1,607.3 lakh people.
#   Serious violent crime: NCRB's violent crimes without Hurt or Grievous Hurt, 49,120 cases over 1,607.3 lakh.
NCRB_METRO_AVG_REGISTERED_CRIME = 492.4
NCRB_METRO_AVG_SERIOUS_VIOLENT_CRIME = 30.6
CRIME_MULTIPLES = [(0.2, 25), (0.5, 20), (1.0, 15), (1.6, 8), (2.4, 2)]


def _scaled_anchors(average: float) -> list:
    return [(round(average * multiple, 1), points) for multiple, points in CRIME_MULTIPLES]


REGISTERED_CRIME_ANCHORS = _scaled_anchors(NCRB_METRO_AVG_REGISTERED_CRIME)
SERIOUS_VIOLENT_CRIME_ANCHORS = _scaled_anchors(NCRB_METRO_AVG_SERIOUS_VIOLENT_CRIME)
LITERACY_ANCHORS = [(50, 2), (65, 8), (75, 13), (85, 17), (95, 20)]
# Temperature has a comfortable range, 20-28 °C, where the score is full; it falls away on either side.
TEMPERATURE_ANCHORS = [(5, 2), (12.5, 7), (17.5, 12), (20, 15), (28, 15), (30.5, 12), (34.5, 7), (40, 2)]
DENSITY_ANCHORS = [(1000, 10), (3500, 9), (7500, 7), (15000, 4), (25000, 2)]


def _interpolate(value: float, anchors: list) -> float:
    """Points for `value`: a straight line between neighbouring anchors, flat beyond the ends."""
    if value <= anchors[0][0]:
        return float(anchors[0][1])
    for (x0, y0), (x1, y1) in zip(anchors, anchors[1:]):
        if value <= x1:
            return y0 + (y1 - y0) * (value - x0) / (x1 - x0)
    return float(anchors[-1][1])


def _points(value: float, anchors: list) -> float:
    return round(_interpolate(value, anchors), 1)


def calculate_aqi_score(aqi: int) -> float:
    """
    Air Quality Index Score (out of 30)
    Lower AQI = Better air quality = Higher score

    30 points at AQI 25 or better, 25 at 75, 18 at 125, 10 at 175, falling to 0 at 250 and above.
    """
    return _points(aqi, AQI_ANCHORS)


def calculate_registered_crime_score(crime_rate: float) -> float:
    """Registered crime (everyday and serious, per 100k) scored out of 25: 15 points at the NCRB metro average."""
    return _points(crime_rate, REGISTERED_CRIME_ANCHORS)


def calculate_violent_crime_score(violent_crime_rate: float) -> float:
    """Serious violent crime (per 100k) scored out of 25: 15 points at the NCRB metro average."""
    return _points(violent_crime_rate, SERIOUS_VIOLENT_CRIME_ANCHORS)


def calculate_crime_score(crime_rate: float, violent_crime_rate: float | None = None) -> float:
    """
    Crime Score (out of 25)
    Lower crime = Safer = Higher score

    The average of two scores, each out of 25: registered crime and serious violent crime. A city with no violent
    crime figure (outside the embedded dataset) is scored on registered crime alone.
    """
    registered = calculate_registered_crime_score(crime_rate)
    if violent_crime_rate is None:
        return registered
    return round((registered + calculate_violent_crime_score(violent_crime_rate)) / 2, 1)


def calculate_literacy_score(literacy_rate: float) -> float:
    """
    Literacy Rate Score (out of 20)
    Higher literacy rate = Better education = Higher score

    2 points at 50% or below, 8 at 65%, 13 at 75%, 17 at 85%, up to 20 at 95% and above.
    """
    return _points(literacy_rate, LITERACY_ANCHORS)


def calculate_temperature_score(temp: float) -> float:
    """
    Temperature Score (out of 15)
    Moderate temperatures get higher scores

    15 points from 20 to 28 °C (the comfortable range). Outside it the score falls: 12 at 17.5 and 30.5 °C,
    7 at 12.5 and 34.5 °C, and 2 at 5 °C or below and 40 °C or above.
    """
    return _points(temp, TEMPERATURE_ANCHORS)


def calculate_density_score(density: int) -> float:
    """
    Population Density Score (out of 10)
    Lower density = less crowded = Higher score

    Based on Census 2011 distribution for Indian cities: 10 points at 1000 people per km² or fewer,
    9 at 3500, 7 at 7500, 4 at 15000, and 2 at 25000 and above.
    """
    return _points(density, DENSITY_ANCHORS)


# =============================================================================
# SCORE BREAKDOWN & WEIGHTED CALCULATION
# =============================================================================

def get_score_breakdown(metrics) -> dict:
    """Generate detailed score breakdown for each parameter."""
    # Calculate individual parameter scores (each out of their max: AQI=30, Crime=25, Literacy=20, Temp=15, Density=10)
    aqi_score = calculate_aqi_score(metrics.aqi)
    violent_crime_rate = getattr(metrics, "violent_crime_rate", None)
    crime_score = calculate_crime_score(metrics.crime_rate, violent_crime_rate)
    literacy_score = calculate_literacy_score(metrics.literacy_rate)
    temperature_score = calculate_temperature_score(metrics.avg_temperature)
    density_score = calculate_density_score(metrics.population_density)
    
    # The individual max scores already represent the weight percentages
    # AQI=30 (30%), Crime=25 (25%), Literacy=20 (20%), Temperature=15 (15%), Density=10 (10%) = 100 total
    # So we just return them directly - summing gives score out of 100
    weighted_scores = {
        "aqi": aqi_score,
        "crime": crime_score,
        "literacy": literacy_score,
        "temperature": temperature_score,
        "density": density_score,
    }
    
    # Also provide the raw scores (for display)
    raw_scores = {
        "aqi": aqi_score,
        "crime": crime_score,
        "literacy": literacy_score,
        "temperature": temperature_score,
        "density": density_score,
    }
    
    return {
        "aqi_score": aqi_score,
        "crime_score": crime_score,
        "crime_registered_score": calculate_registered_crime_score(metrics.crime_rate),
        "crime_violent_score": calculate_violent_crime_score(violent_crime_rate) if violent_crime_rate is not None else None,
        "literacy_score": literacy_score,
        "temperature_score": temperature_score,
        "density_score": density_score,
        "weighted_scores": weighted_scores,
        "raw_scores": raw_scores,
    }


def identify_strengths_weaknesses(breakdown: dict) -> dict:
    """Identify strengths and weaknesses based on score thresholds."""
    strengths = []
    weaknesses = []
    
    mapping = {
        "Air Quality": breakdown["aqi_score"],
        "Safety (Crime)": breakdown["crime_score"],
        "Education (Literacy)": breakdown["literacy_score"],
        "Climate (Temperature)": breakdown["temperature_score"],
        "Crowding (Density)": breakdown["density_score"]
    }
    
    # Thresholds: score >= 80% of max = strength, <= 40% = weakness
    max_scores = {"Air Quality": 30, "Safety (Crime)": 25, "Education (Literacy)": 20, 
                  "Climate (Temperature)": 15, "Crowding (Density)": 10}
    
    for param, score in mapping.items():
        max_score = max_scores.get(param, 100)
        percentage = (score / max_score) * 100
        
        if percentage >= 80:
            strengths.append(param)
        elif percentage <= 40:
            weaknesses.append(param)
            
    return {"strengths": strengths, "weaknesses": weaknesses}


def get_score_classification(score: int) -> str:
    """Classify livability score into categories."""
    if score >= 90:
        return "Excellent"
    if score >= 75:
        return "Very Good"
    if score >= 60:
        return "Good"
    if score >= 40:
        return "Average"
    return "Needs Improvement"


def calculate_livability_score(metrics) -> dict:
    """
    Calculate the final livability score with full breakdown.
    
    Returns:
        dict with:
        - final_score: 0-100
        - classification: Excellent/Very Good/Good/Average/Needs Improvement
        - breakdown: detailed parameter scores
    """
    breakdown = get_score_breakdown(metrics)
    weighted = breakdown["weighted_scores"]
    
    # Sum weighted scores (already in their max-point scale). Round half up, so the whole number always matches
    # what the app shows when it adds up the one-decimal parameter points.
    final_score = math.floor(round(sum(weighted.values()), 1) + 0.5)
    
    # Clamp to 0-100
    final_score = max(0, min(100, final_score))
    
    # Get classification
    classification = get_score_classification(final_score)
    
    # Add strengths/weaknesses
    sw = identify_strengths_weaknesses(breakdown)
    breakdown.update(sw)
    
    return {
        "final_score": final_score,
        "classification": classification,
        "breakdown": breakdown
    }


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def suggest_alternatives(city_name: str) -> list:
    """Suggest cities with higher livability scores."""
    from core.models import City
    try:
        current_city = City.objects.get(name__iexact=city_name)
        current_score = current_city.metrics.livability_score
        alternatives = City.objects.filter(
            metrics__livability_score__gt=current_score
        ).exclude(id=current_city.id).order_by('-metrics__livability_score')[:3]
        return [alt.name for alt in alternatives]
    except Exception:
        return []


def generate_comparison_summary(cities_data: list) -> str:
    """Generate AI-friendly summary of city comparison."""
    if not cities_data:
        return "No data provided for comparison."
    
    sorted_cities = sorted(cities_data, key=lambda x: x['metrics']['livability_score'], reverse=True)
    best_city = sorted_cities[0]
    
    summary = f"{best_city['name']} comes out on top with a livability score of {best_city['metrics']['livability_score']}. "
    summary += f"It has notable strengths in {', '.join(best_city['score_breakdown']['strengths']) if best_city['score_breakdown']['strengths'] else 'several areas'}."
    
    if len(sorted_cities) > 1:
        second_city = sorted_cities[1]
        summary += f" Meanwhile, {second_city['name']} trails with a score of {second_city['metrics']['livability_score']}."
        
    return summary