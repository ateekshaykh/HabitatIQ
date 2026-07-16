"""
Livability Scoring Engine

Implements the scoring rules as specified:
- Air Quality Index: 30% weight
- Crime Rate: 25% weight  
- Literacy Rate: 20% weight
- Average Temperature: 15% weight
- Population Density: 10% weight
"""

from django.conf import settings


# =============================================================================
# INDIVIDUAL PARAMETER SCORING (Out of max points)
# =============================================================================

def calculate_aqi_score(aqi: int) -> int:
    """
    Air Quality Index Score (out of 30)
    Lower AQI = Better air quality = Higher score
    
    0-50: 30 (Good)
    51-100: 25 (Moderate)
    101-150: 18 (Unhealthy for Sensitive Groups)
    151-200: 10 (Unhealthy)
    Above 200: 0 (Very Unhealthy)
    """
    if aqi <= 50:
        return 30
    if aqi <= 100:
        return 25
    if aqi <= 150:
        return 18
    if aqi <= 200:
        return 10
    return 0


def calculate_crime_score(crime_rate: float) -> int:
    """
    Crime Rate Score (out of 25)
    Lower crime rate = Safer = Higher score
    
    Crime rate is categorized and scored:
    - Very Low (below 150): 25
    - Low (150-300): 20
    - Moderate (300-500): 15
    - High (500-800): 8
    - Very High (above 800): 2
    """
    if crime_rate < 150:
        return 25
    if crime_rate <= 300:
        return 20
    if crime_rate <= 500:
        return 15
    if crime_rate <= 800:
        return 8
    return 2


def calculate_literacy_score(literacy_rate: float) -> int:
    """
    Literacy Rate Score (out of 20)
    Higher literacy rate = Better education = Higher score
    
    Above 90%: 20
    80-90%: 17
    70-79%: 13
    60-69%: 8
    Below 60%: 2
    """
    if literacy_rate > 90:
        return 20
    if literacy_rate >= 80:
        return 17
    if literacy_rate >= 70:
        return 13
    if literacy_rate >= 60:
        return 8
    return 2


def calculate_temperature_score(temp: float) -> int:
    """
    Temperature Score (out of 15)
    Moderate temperatures get higher scores
    
    20-28°C: 15 (Optimal comfort range)
    16-19°C or 29-32°C: 12 (Acceptable)
    10-15°C or 33-36°C: 7 (Extreme)
    Below 10°C or Above 36°C: 2 (Very extreme)
    """
    if 20 <= temp <= 28:
        return 15
    if (16 <= temp <= 19) or (29 <= temp <= 32):
        return 12
    if (10 <= temp <= 15) or (33 <= temp <= 36):
        return 7
    return 2


def calculate_density_score(density: int) -> int:
    """
    Population Density Score (out of 10)
    Moderate density is preferred
    
    Based on Census 2011 distribution for Indian cities:
    - Very Low (below 2000): 10
    - Low (2000-5000): 9
    - Moderate (5000-10000): 7
    - High (10000-20000): 4
    - Very High (above 20000): 2
    """
    if density < 2000:
        return 10
    if density <= 5000:
        return 9
    if density <= 10000:
        return 7
    if density <= 20000:
        return 4
    return 2


# =============================================================================
# SCORE BREAKDOWN & WEIGHTED CALCULATION
# =============================================================================

def get_score_breakdown(metrics) -> dict:
    """Generate detailed score breakdown for each parameter."""
    # Calculate individual parameter scores (each out of their max: AQI=30, Crime=25, Literacy=20, Temp=15, Density=10)
    aqi_score = calculate_aqi_score(metrics.aqi)
    crime_score = calculate_crime_score(metrics.crime_rate)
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
        "Safety (Crime Rate)": breakdown["crime_score"],
        "Education (Literacy)": breakdown["literacy_score"],
        "Climate (Temperature)": breakdown["temperature_score"],
        "Crowding (Density)": breakdown["density_score"]
    }
    
    # Thresholds: score >= 80% of max = strength, <= 40% = weakness
    max_scores = {"Air Quality": 30, "Safety (Crime Rate)": 25, "Education (Literacy)": 20, 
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
    
    # Sum weighted scores (already in their max-point scale)
    final_score = sum(weighted.values())
    final_score = round(final_score)
    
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