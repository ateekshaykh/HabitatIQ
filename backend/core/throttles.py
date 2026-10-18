from rest_framework.throttling import AnonRateThrottle


class ChatBurstThrottle(AnonRateThrottle):
    """Short-window limit per client IP on the AI chat endpoint."""
    scope = 'chat_burst'


class ChatDailyThrottle(AnonRateThrottle):
    """Daily cap per client IP, bounding OpenAI spend when AI_PROVIDER=openai."""
    scope = 'chat_daily'
