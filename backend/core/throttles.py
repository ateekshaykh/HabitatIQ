from rest_framework.throttling import AnonRateThrottle


class ChatBurstThrottle(AnonRateThrottle):
    """Short-window limit per client IP on the AI chat endpoint."""
    scope = 'chat_burst'


class ChatDailyThrottle(AnonRateThrottle):
    """Daily cap per client IP, bounding OpenAI spend when AI_PROVIDER=openai."""
    scope = 'chat_daily'


class CityDataThrottle(AnonRateThrottle):
    """Per-IP limit on the city endpoints, which can trigger live weather and air-quality requests to outside services."""
    scope = 'city_data'


class CompareThrottle(AnonRateThrottle):
    """Per-IP limit on comparisons, each of which saves a database row."""
    scope = 'compare'
