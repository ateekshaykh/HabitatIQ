import difflib
import json
import logging
import re
from django.conf import settings

from openai import OpenAI

from services import jev_client
from services.data_service import get_top_cities, get_comparison_data, get_city
from services.scoring_engine import generate_comparison_summary

logger = logging.getLogger(__name__)


# Initialize OpenAI client (only if API key is configured)
def _get_openai_client():
    api_key = getattr(settings, 'OPENAI_API_KEY', None)
    if api_key:
        return OpenAI(
            api_key=api_key,
            # Ask for gzip/deflate only. If an old Brotli package is installed next to a newer HTTP stack, a
            # brotli-compressed reply fails to decode ("process() takes no keyword arguments"). These replies are
            # a few hundred bytes, so skipping brotli costs nothing and removes the dependency on its version.
            default_headers={'Accept-Encoding': 'gzip, deflate'},
            # The SDK default waits up to 10 minutes; a chat request should give up well before a worker is killed.
            timeout=30.0,
            max_retries=1,
        )
    return None


def _available_city_names() -> str:
    from core.models import City

    try:
        return ", ".join(City.objects.order_by("name").values_list("name", flat=True))
    except Exception:
        return "(unavailable)"


def _build_system_prompt() -> str:
    """Build the system prompt for the AI agent."""
    return """You are HabitatIQ, an AI assistant that helps users discover the best cities to live in India.

You have access to detailed livability data including:
- Air Quality Index (AQI) - lower is better
- Safety: reported crime and serious violent crime (per 100k population, NCRB 2024) - lower is better. Some cities' figures are marked approximate (whole district or police area); say so when it applies. NCRB cautions that crime figures alone should not be used to rank cities.
- Literacy Rate (%) - higher is better
- Average Temperature (°C) - moderate (20-28°C) is ideal
- Population Density (per sq km) - lower is better: less crowded cities score higher
- Population (2011 Census, within municipal limits) - shown for information only, it is not part of the score. If a city's data has no population, say that figure is not available for it instead of estimating one.
- Overall Livability Score (0-100)

Your role is to:
1. Answer questions about Indian cities
2. Recommend cities based on user preferences
3. Compare cities on various parameters
4. Explain livability scores in detail

If the user only greets you or makes small talk (for example "Hi"), greet them back briefly, say what you can help with (finding a city, comparing cities, explaining livability scores) and invite them to ask. Do not mention data, cities or metrics as if the user had raised them.

When comparing cities, the app shows a table and a chart with every number next to your answer, so give a short verdict (which city is stronger and why, in two or three sentences) instead of listing each metric. Likewise, when describing one city the app shows a card with its score and every metric, so write a short overview (two or three sentences on what stands out) and do not list the metrics as bullet points. Use plain text; **bold** is fine for a few key words.

Use the conversation so far to understand follow-up questions ("them", "the breakdown", "tell me more") and keep talking about the cities the conversation is about. Never bring in other cities as the subject of your answer unless the user asks for suggestions. If it is unclear which city a question is about, ask the user which city they mean.

Always be helpful, concise, and base your answers on the available data.
If you need specific city data, ask the user which city they're interested in.
If a user asks about a city that is not in the available list below, say it is not covered and suggest alternatives from the list.
Never say you lack data for a city that is in the list: its data is supplied with the question, and if something specific is missing, answer from the figures you do have.

Available cities: {cities}""".replace("{cities}", _available_city_names())


def _build_user_prompt(message: str, context: dict = None) -> str:
    """Build the user prompt with optional context."""
    prompt = message
    if context:
        prompt += (
            "\n\nReference data from the HabitatIQ database. The user did not write or see this; "
            "use it only when it helps answer their message, and never refer to it as 'this data' or 'the data you shared':\n"
        )
        for key, value in context.items():
            prompt += f"- {key}: {json.dumps(value, indent=2)}\n"
    return prompt


def _get_city_context(city_names: list[str]) -> dict:
    """Get detailed context for specified cities."""
    if not city_names:
        return {}
    
    try:
        data = get_comparison_data(city_names)
        return {"cities": data}
    except Exception:
        return {}


def _metric_reason(metric: str, city_metrics: dict, prefix: str) -> str:
    """One line saying what a recommendation is based on; crime shows both of its figures."""
    value = city_metrics[metric]
    if metric == "crime_rate" and city_metrics.get("violent_crime_rate") is not None:
        approx = " (approximate)" if city_metrics.get("crime_basis", "published") != "published" else ""
        return f"{prefix}safety: {value} reported, {city_metrics['violent_crime_rate']} serious violent per 100k{approx}"
    return f"{prefix}{metric.replace('_', ' ')}: {value}"


def _get_top_cities_context(metric: str = None, limit: int = 5) -> dict:
    """Get top cities by metric."""
    import logging
    try:
        if metric:
            cities = get_top_cities(metric=metric, limit=limit)
        else:
            cities = get_top_cities(limit=limit)
        return {"top_cities": cities}
    except Exception as e:
        logging.error(f"Error getting top cities: {e}")
        return {}


def _classify_intent_with_ai(client: OpenAI, message: str) -> str:
    """Use AI to classify the user intent. Raises if the API call fails."""
    response = client.chat.completions.create(
        model=getattr(settings, 'OPENAI_MODEL', 'gpt-4'),
        messages=[
            {"role": "system", "content": """Classify the user message into exactly one of these intents:
- recommendation: The user wants cities picked, ranked or suggested. This includes any "which city has the best/cleanest/safest/lowest/highest ..." question, superlatives, and requests for a city suited to a need such as family, health or budget.
- comparison: The user wants two or more named cities compared.
- city_info: The user wants details about one specific named city.
- general_question: Only questions that do not ask for cities to be picked, ranked or described, such as how scores are calculated or what a metric means.

Examples:
"Which city has the cleanest air?" -> recommendation
"Where should my family live?" -> recommendation
"Safest place to live?" -> recommendation
"Delhi vs Mumbai" -> comparison
"Tell me about Pune" -> city_info
"How is the livability score calculated?" -> general_question
"What does AQI mean?" -> general_question

When a message could be a recommendation or a general question, choose recommendation.
Respond with ONLY the intent name, nothing else."""},
            {"role": "user", "content": message}
        ],
        max_tokens=20,
        temperature=0
    )
    intent = response.choices[0].message.content.strip().lower()
    # Validate intent
    valid_intents = ["recommendation", "comparison", "city_info", "general_question"]
    return intent if intent in valid_intents else "general_question"


# Other names people use for the cities in the database: former names, local spellings and common misspellings.
# They come first because fuzzy matching alone would turn "Banglore" into Mangalore and "Madras" into Madurai.
_CITY_ALIASES = {
    "Bengaluru": ["bangalore", "bengalore", "bangaluru", "banglore", "bangalor", "bengluru", "bengalooru"],
    "Mumbai": ["bombay", "mumbay", "mumbi"],
    "Chennai": ["madras", "chenai", "chennei"],
    "Kolkata": ["calcutta", "kolkatta", "culcutta"],
    "Thiruvananthapuram": ["trivandrum", "thiruvanthapuram", "thiruvananthpuram", "tvm"],
    "Mysore": ["mysuru", "mysoor"],
    "Visakhapatnam": ["vizag", "vishakhapatnam", "vishakapatnam", "visakapatnam"],
    "Kochi": ["cochin"],
    "Kozhikode": ["calicut"],
    "Tiruchirappalli": ["trichy", "tiruchirapalli", "trichirapalli"],
    "Varanasi": ["benaras", "banaras", "kashi"],
    "Prayagraj": ["allahabad"],
    "Mangalore": ["mangaluru"],
    "Hubli": ["hubballi"],
    "Hyderabad": ["hydrabad", "hyderbad"],
    "Delhi": ["dilli"],
    "Ahmedabad": ["amdavad"],
    "Nashik": ["nasik"],
}

# Words that look a little like a city name but never mean one.
_NOT_CITIES = {"india", "indian", "indians", "asia"}

# A fuzzy match is only trusted when the first letter agrees: typos rarely change it, and it keeps
# "Banglore" away from Mangalore.
_AUTO_ACCEPT_RATIO = 0.9
_SUGGEST_RATIO = 0.74
_NAME_PREPOSITIONS = {"about", "in", "of", "for", "to", "with", "vs", "versus", "and", "between", "than", "compare", "like", "near"}


def _city_names_in_db() -> list[str]:
    from core.models import City

    try:
        return list(City.objects.values_list("name", flat=True))
    except Exception:
        return []


def _words(message: str):
    return [(m.start(), m.group()) for m in re.finditer(r"[A-Za-z]+", message)]


def _best_fuzzy(word: str, names: list[str]):
    """The closest city name to `word` that starts with the same letter, with its similarity, or (None, 0)."""
    word = word.lower()
    best, best_ratio = None, 0.0
    for name in names:
        low = name.lower()
        if low[0] != word[0]:
            continue
        ratio = difflib.SequenceMatcher(None, word, low).ratio()
        # Same letters in a different order ("Dehli" for Delhi) is a transposition typo, so trust it.
        if sorted(word) == sorted(low) and len(word) >= 4:
            ratio = max(ratio, _AUTO_ACCEPT_RATIO)
        if ratio > best_ratio:
            best, best_ratio = name, ratio
    return best, best_ratio


def _extract_cities_from_message(message: str) -> list[str]:
    """Cities named in the message, in the order they appear: exact names, alternate names, then near-certain typos."""
    names = _city_names_in_db()
    if not names:
        return []
    msg_lower = message.lower()
    found: dict[str, int] = {}

    for name in names:
        position = msg_lower.find(name.lower())
        if position != -1:
            found[name] = position

    for city, aliases in _CITY_ALIASES.items():
        if city in found or city not in names:
            continue
        for alias in aliases:
            match = re.search(rf"\b{re.escape(alias)}\b", msg_lower)
            if match:
                found[city] = match.start()
                break

    known = {n.lower() for n in names}
    aliased = {a for aliases in _CITY_ALIASES.values() for a in aliases}
    for position, word in _words(message):
        low = word.lower()
        if len(word) < 5 or low in known or low in aliased or low in _NOT_CITIES:
            continue
        city, ratio = _best_fuzzy(word, names)
        if city and ratio >= _AUTO_ACCEPT_RATIO and city not in found:
            found[city] = position

    return sorted(found, key=found.get)


def _suggest_city(message: str, matched: list[str]):
    """
    A city the user probably meant but spelled too differently to trust, as (what they typed, city), else None.
    Only words that look like a place name are considered (capitalised, or after "about", "in", "vs"...), so ordinary
    words in a question are never mistaken for a city.
    """
    names = _city_names_in_db()
    if not names:
        return None
    known = {n.lower() for n in names}
    aliased = {a for aliases in _CITY_ALIASES.values() for a in aliases}
    words = _words(message)
    best = None
    for index, (position, word) in enumerate(words):
        low = word.lower()
        if len(word) < 4 or low in known or low in aliased or low in _NOT_CITIES:
            continue
        previous = words[index - 1][1].lower() if index else ""
        looks_like_a_name = (word[0].isupper() and index > 0) or previous in _NAME_PREPOSITIONS
        if not looks_like_a_name:
            continue
        city, ratio = _best_fuzzy(word, names)
        if city and city not in matched and ratio >= _SUGGEST_RATIO and (best is None or ratio > best[2]):
            best = (word, city, ratio)
    return (best[0], best[1]) if best else None


def _determine_metric_from_message(message: str) -> str:
    """Determine which metric the user is interested in."""
    msg = message.lower()
    
    if "air" in msg or "pollution" in msg or "aqi" in msg:
        return "aqi"
    elif "crime" in msg or "safe" in msg or "security" in msg:
        return "crime_rate"
    elif "education" in msg or "literacy" in msg:
        return "literacy_rate"
    elif "population" in msg or "density" in msg or "crowded" in msg:
        return "population_density"
    elif "temperature" in msg or "climate" in msg or "weather" in msg:
        return "avg_temperature"
    
    return None


def _metric_for(message: str, reading: dict):
    """The metric Jev is sure of, otherwise the one the keywords suggest. None means overall livability."""
    if reading and "metric" in reading:
        return None if reading["metric"] == "livability_score" else reading["metric"]
    return _determine_metric_from_message(message)


def _generate_ai_response(client: OpenAI, message: str, intent: str, city_names: list[str] = None,
                          history: list[dict] = None, from_history: bool = False, reading: dict = None) -> dict:
    """Generate a response using OpenAI. Raises if the API call fails, so the caller can fall back."""
    msg_lower = message.lower()
    city_names = city_names if city_names is not None else _extract_cities_from_message(message)
    history = history or []

    # Gather relevant context based on intent
    context = {}
    metric = _metric_for(message, reading)
    
    if intent == "comparison" and len(city_names) >= 2:
        context = _get_city_context(city_names[:3])
    elif intent == "city_info" and city_names:
        context = _get_city_context([city_names[0]])
    else:
        if intent == "recommendation":
            context = _get_top_cities_context(metric=metric, limit=5)
        else:
            # For general questions, provide some general context
            context = _get_top_cities_context(limit=3)
        # Any city the user names always comes with its own data, whatever the intent. Without it the model
        # only sees other cities and wrongly says it has no data for the one that was asked about.
        if city_names:
            context.update(_get_city_context(city_names[:3]))
    
    # Build the prompt
    system_prompt = _build_system_prompt()
    user_prompt = _build_user_prompt(message, context)
    if intent == "recommendation" and context.get("top_cities"):
        # The app shows cards for the first three cities in this order, so the text has to agree with them.
        top_names = [c["name"] for c in context["top_cities"][:3]]
        user_prompt += (
            f"\n\nThe top_cities list is already ranked best first for this request. Recommend {', '.join(top_names)} "
            "in exactly that order and do not re-rank them by livability score or mention other cities as picks; "
            "the app shows a card for each of them next to your answer."
        )
    if from_history and city_names:
        user_prompt += (
            f"\n\nThe user is following up on the earlier conversation about: {', '.join(city_names)}. "
            "Answer about these cities only."
        )

    response = client.chat.completions.create(
        model=getattr(settings, 'OPENAI_MODEL', 'gpt-4'),
        messages=[
            {"role": "system", "content": system_prompt},
            *[{"role": h["role"], "content": h["content"]} for h in history[-MAX_HISTORY_FOR_MODEL:]],
            {"role": "user", "content": user_prompt}
        ],
        max_tokens=500,
        temperature=0.7
    )
    
    ai_message = response.choices[0].message.content
    
    result = {
        "message": ai_message,
        "intent": intent,
        "data": context,
        "recommendations": [],
        "follow_up_questions": []
    }
    
    # Same key as the rule-based answer, so the app can show its comparison table and chart.
    if intent == "comparison" and len(context.get("cities", [])) >= 2:
        result["data"] = {"comparison": context["cities"]}

    # Same key as the rule-based answer, so the app can show its city card.
    if intent == "city_info" and len(context.get("cities", [])) == 1:
        result["data"] = {"city": context["cities"][0]}
    elif intent != "comparison" and len(context.get("cities", [])) == 1:
        result["data"] = {**context, "city": context["cities"][0]}

    # Always add structured recommendations from actual data (not just OpenAI's generic response)
    if intent == "recommendation" and "top_cities" in context:
        for city in context.get("top_cities", [])[:3]:
            # Get the actual metric value based on the requested metric
            city_metrics = city.get("metrics", {})
            if metric and metric in city_metrics:
                metric_value = city_metrics[metric]
                display_score = metric_value
                reason = _metric_reason(metric, city_metrics, "")
            else:
                display_score = city_metrics.get("livability_score")
                reason = f"Strong performance in {metric or 'overall livability'}"
            
            result["recommendations"].append({
                "city": city.get("name"),
                "score": display_score,
                "metric": metric,
                "reason": reason,
                "strengths": city.get("score_breakdown", {}).get("strengths", []),
                "weaknesses": city.get("score_breakdown", {}).get("weaknesses", [])
            })
    
    recommended = [r["city"] for r in result["recommendations"]]
    result["follow_up_questions"] = _generate_follow_questions(intent, city_names, metric, recommended)

    return result


def _generate_follow_questions(intent: str, cities: list[str], metric: str = None,
                               recommended: list[str] = None) -> list[str]:
    """Generate relevant follow-up questions. They name their cities, so each one stands on its own."""
    recommended = recommended or []

    if intent == "recommendation":
        if metric:
            return [
                f"What about cities with lower {metric.replace('_', ' ')}?",
                "Show me cities with better air quality",
                "Which city has the lowest crime rate?"
            ]
        if len(recommended) >= 2:
            return [
                f"Tell me more about {recommended[0]}",
                f"Compare {recommended[0]} and {recommended[1]}",
                "Which city has the cleanest air?"
            ]
    elif intent == "comparison":
        if len(cities) >= 2:
            return [
                f"Show me the detailed breakdown of {' and '.join(cities[:3])}",
                f"What makes {cities[0]} better than {cities[1]}?",
                f"Suggest a city similar to {cities[0]}"
            ]
        return [
            "Compare Pune and Nashik",
            "Compare Delhi and Mumbai"
        ]
    elif intent == "city_info" and cities:
        return [
            f"What are alternatives to {cities[0]}?",
            f"Compare {cities[0]} with another city",
            "Show me other cities in the same state"
        ]

    return [
        "Suggest a city for my family",
        "Which city has the cleanest air?",
        "Compare two cities for me"
    ]


def _fallback_response(message: str, intent: str = None, city_names: list[str] = None, reading: dict = None) -> dict:
    """Rule-based fallback when AI is not available. Cities and intent arrive already resolved from the conversation."""
    intent = intent or classify_intent(message)
    msg_lower = message.lower()
    
    response = {
        "message": "",
        "intent": intent,
        "data": {},
        "recommendations": [],
        "follow_up_questions": []
    }
    
    if intent == "recommendation":
        metric = _metric_for(message, reading)
        if not metric:
            metric = "livability_score"
            
        top_cities = get_top_cities(metric=metric, limit=3)
        
        if not top_cities:
            response["message"] = "I couldn't load city recommendations right now. Please try again in a moment."
            response["follow_up_questions"] = [
                "Which city has the cleanest air?",
                "What about other parameters like crime rate?",
            ]
            return response

        response["message"] = f"Based on your request, here are the top recommended cities. I focused on '{metric.replace('_', ' ')}' as a key factor."
        response["data"] = {"top_cities": top_cities}
        
        for city in top_cities:
            # Get the actual metric value based on the requested metric
            city_metrics = city.get("metrics", {})
            if metric and metric in city_metrics:
                metric_value = city_metrics[metric]
                display_score = metric_value
                reason = _metric_reason(metric, city_metrics, "Excellent ")
            else:
                display_score = city_metrics.get("livability_score")
                reason = f"Excellent {metric.replace('_', ' ')}"
            
            response["recommendations"].append({
                "city": city["name"],
                "score": display_score,
                "metric": metric,
                "reason": reason,
                "strengths": city.get("score_breakdown", {}).get("strengths", []),
                "weaknesses": city.get("score_breakdown", {}).get("weaknesses", [])
            })
            
        response["follow_up_questions"] = [
            f"Tell me more about {top_cities[0]['name']}",
            "What about other parameters like crime rate?",
            "Can you compare these cities?"
        ]
        
    elif intent == "comparison":
        detected_cities = city_names if city_names is not None else _extract_cities_from_message(message)

        if len(detected_cities) >= 2:
            comp_data = get_comparison_data(detected_cities[:3])
            summary = generate_comparison_summary(comp_data)
            response["message"] = f"Here is a comparison between {', '.join(detected_cities[:3])}.\n\n{summary}"
            response["data"] = {"comparison": comp_data}
            response["follow_up_questions"] = [
                f"What makes {detected_cities[0]} better in AQI?",
                "Suggest a third alternative."
            ]
        else:
            response["message"] = "I see you want a comparison. Could you specify at least two cities you want to compare?"
            response["follow_up_questions"] = [
                "Compare Pune and Nashik",
                "Compare Delhi and Mumbai"
            ]
            
    elif intent == "city_info":
        detected_cities = city_names if city_names is not None else _extract_cities_from_message(message)

        if detected_cities:
            city_data = get_city(detected_cities[0])
            response["message"] = city_data.get("ai_explanation", "City information not available.")
            response["data"] = {"city": city_data}
            response["follow_up_questions"] = [
                f"What are alternative cities to {detected_cities[0]}?",
                f"Compare {detected_cities[0]} with Pune."
            ]
        else:
             response["message"] = "Could you specify the city you want information about?"
        
    else:
        response["message"] = "I can help you find the best city to live in, compare different cities, or provide detailed livability metrics for specific locations in India. How can I assist you today?"
        response["follow_up_questions"] = [
            "Suggest a city for my family",
            "Which city has the cleanest air?",
            "Compare Pune and Bengaluru"
        ]
        
    return response


def classify_intent(message: str) -> str:
    """Classify user intent (rule-based fallback)."""
    msg = message.lower()
    
    # Extended keywords to catch more recommendation queries including superlatives
    recommendation_keywords = [
        "suggest", "recommend", "best", "good", "suitable", "family", "ideal",
        "cleanest", "clean", "lowest", "highest", "safest", "most livable",
        "top", "worst", "poorest", "healthiest", "most affordable",
        "parameter", "parameters", "metrics", "details", "more about", "other"
    ]
    comparison_keywords = ["compare", "vs", "versus", "between", "difference"]
    
    # Check for city names FIRST - if a city is mentioned with specific info request
    from core.models import City
    try:
        city_names = [c.name.lower() for c in City.objects.all()]
        for city in city_names:
            if city in msg:
                # If asking for info about a specific city
                if any(kw in msg for kw in ["tell me more", "more about", "information", "details", "about", "info"]):
                    return "city_info"
                # If asking about a specific metric for a city
                if any(kw in msg for kw in ["aqi", "air", "pollution", "crime", "safety", "literacy", "education", 
                                            "temperature", "climate", "weather", "population", "density"]):
                    return "recommendation"
    except Exception:
        pass
    
    if any(kw in msg for kw in comparison_keywords):
        return "comparison"
    elif any(kw in msg for kw in recommendation_keywords):
        return "recommendation"
    
    # Check for city names without specific context
    try:
        city_names = [c.name.lower() for c in City.objects.all()]
        for city in city_names:
            if city in msg:
                if "information" in msg or "about" in msg or "tell me" in msg:
                    return "city_info"
    except Exception:
        pass
            
    return "general_question"


MAX_HISTORY_FOR_MODEL = 6

# Follow-ups that only make sense about cities already in the conversation: "the detailed breakdown", "tell me more",
# "compare them", "is it safe?". A question that explains how scoring works is general, so it is excluded below.
_FOLLOW_UP = re.compile(
    r"\b(break\s?down|details?|detailed|more (?:about|info|information)|tell me more|elaborate|them|those|these|both|"
    r"it|its|that city|this city|that one|this one|the (?:first|second|third|last|top) one|which (?:one|is better))\b",
    re.IGNORECASE,
)
_ABOUT_SCORING = re.compile(r"how (?:is|are|do|does)|calculat|what (?:is|does|are)|\bmean", re.IGNORECASE)


def _clean_history(history) -> list[dict]:
    """Keep only well-formed user/assistant turns, so a bad client payload cannot reach the prompt."""
    cleaned = []
    for item in history or []:
        if not isinstance(item, dict) or item.get("role") not in ("user", "assistant"):
            continue
        content = item.get("content")
        if not isinstance(content, str) or not content.strip():
            continue
        cities = item.get("cities")
        cities = [c for c in cities if isinstance(c, str)] if isinstance(cities, list) else []
        cleaned.append({"role": item["role"], "content": content[:1000], "cities": cities[:5]})
    return cleaned


def _history_cities(history: list[dict]) -> list[str]:
    """The cities the conversation is currently about: those of the latest turn that mentions any."""
    for item in reversed(history):
        names = item["cities"] if item["role"] == "assistant" and item["cities"] else None
        if names is None and item["role"] == "user":
            names = _extract_cities_from_message(item["content"])
        if names:
            return names
    return []


def _clarification(message: str, follow_ups: list[str] = None) -> dict:
    return {
        "message": message,
        "intent": "clarification",
        "data": {},
        "recommendations": [],
        "follow_up_questions": follow_ups or [],
    }


def _example_cities() -> list[str]:
    """Two real cities to use as examples when asking which city the user means."""
    from core.models import City

    try:
        known = [n for n in ("Pune", "Bengaluru") if City.objects.filter(name=n).exists()]
        if len(known) == 2:
            return known
        top = [c["name"] for c in get_top_cities(limit=2)]
        return (top + ["Pune", "Bengaluru"])[:2]
    except Exception:
        return ["Pune", "Bengaluru"]


def _resolve_request(message: str, history: list[dict], reading: dict = None):
    """
    Work out which cities a message is about, using the conversation when the message names none.

    Returns (intent, city_names, from_history, clarification). A clarification is set when the answer would need a
    city the user never named and the conversation does not supply one, so we ask instead of guessing.
    """
    reading = reading or {}
    names = _extract_cities_from_message(message)
    intent = reading.get("intent") or classify_intent(message)
    # Details of "a city" need a named one; a follow-up without a name is handled below.
    if intent == "city_info" and not names:
        intent = classify_intent(message)
    from_history = False

    # A word that looks like a city but is spelled too differently to trust: check with the user, never guess.
    if not names or (intent == "comparison" and len(names) < 2):
        hit = _suggest_city(message, names)
        if hit:
            typed, city = hit
            retry = f"Compare {names[0]} and {city}" if names and intent == "comparison" else f"Tell me about {city}"
            return intent, names, False, _clarification(
                f"I couldn't find a city called \u201c{typed}\u201d. Did you mean {city}?",
                [retry],
            )

    # The wording rule finds the obvious follow-ups. Jev, when sure, also finds ones like "and the pollution there?"
    # and rules out false alarms. It cannot start a "which city?" question on its own, and a request for new
    # suggestions is not a follow-up unless the wording says it is.
    by_wording = bool(_FOLLOW_UP.search(message)) and not _ABOUT_SCORING.search(message)
    follow_up = reading.get("is_follow_up", by_wording)
    if follow_up and not by_wording:
        follow_up = bool(_history_cities(history)) and reading.get("intent") != "recommendation"

    if not names and follow_up:
        names = _history_cities(history)[:3]
        from_history = bool(names)
        if names:
            intent = "comparison" if len(names) >= 2 else "city_info"
        else:
            first, second = _example_cities()
            return intent, [], False, _clarification(
                "Which city do you mean? Tell me the name of the city you want to know about "
                f"(for example {first} or {second}) and I'll pull up its details.",
                [f"Tell me about {first}", f"Tell me about {second}", f"Compare {first} and {second}"],
            )

    # Two or more named cities means a comparison, even if the wording ("details of Pune and Delhi",
    # "is Pune safer than Delhi?") does not use any of the comparison keywords.
    if intent in ("city_info", "general_question") and len(names) >= 2:
        intent = "comparison"

    if intent == "comparison" and len(names) < 2:
        first, second = _example_cities()
        if names:
            other = first if first != names[0] else second
            return intent, names, from_history, _clarification(
                f"Happy to compare! Which city would you like to compare {names[0]} with?",
                [f"Compare {names[0]} and {other}"],
            )
        return intent, names, from_history, _clarification(
            f"Happy to compare! Which cities would you like me to compare? Tell me at least two (for example {first} and {second}).",
            [f"Compare {first} and {second}"],
        )

    return intent, names, from_history, None


def process_chat_message(message: str, history=None) -> dict:
    """
    Process chat message using AI or fallback to rule-based.

    Uses OpenAI if AI_PROVIDER is set to 'openai' and API key is configured. `history` is the conversation so far
    (oldest first), which lets follow-ups like "show me the detailed breakdown" refer to the cities already discussed.
    """
    history = _clean_history(history)
    reading = jev_client.read_message(message, _history_cities(history)[:3])
    intent, city_names, from_history, clarification = _resolve_request(message, history, reading)
    if clarification:
        return clarification

    # Check if we should use AI
    ai_provider = getattr(settings, 'AI_PROVIDER', 'rule_based')
    client = _get_openai_client() if ai_provider == 'openai' else None

    if client:
        try:
            # The built-in rules decide first so cards appear exactly as in rule-based mode;
            # the model only classifies messages the rules cannot place.
            if intent == "general_question" and "intent" not in reading:
                intent = _classify_intent_with_ai(client, message)

            # Generate response with AI
            return _generate_ai_response(client, message, intent, city_names, history, from_history, reading)
        except Exception:
            # Quota, network, auth or decoding problems: log the cause and answer with the built-in rules,
            # so the visitor still gets recommendations instead of a technical error message.
            logger.warning("OpenAI chat request failed; using the rule-based fallback", exc_info=True)

    # Fall back to rule-based processing
    return _fallback_response(message, intent, city_names, reading)
