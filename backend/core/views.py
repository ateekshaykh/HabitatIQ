import logging

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from django.conf import settings
from django.db import connection
from .serializers import ChatRequestSerializer
from services.data_service import get_all_cities, search_cities, get_city, get_comparison_data
from services.ai_agent import process_chat_message
from services.scoring_engine import generate_comparison_summary
from .auth import AccessCodeThrottle, code_matches, issue_token, request_has_valid_token
from .throttles import ChatBurstThrottle, ChatDailyThrottle, CityDataThrottle, CompareThrottle
from .models import ComparisonHistory, City, UserQuery

class CityListView(APIView):
    throttle_classes = [CityDataThrottle]

    def get(self, request):
        search_query = request.query_params.get('search', None)
        if search_query:
            cities = search_cities(search_query)
        else:
            cities = get_all_cities()
        return Response(cities, status=status.HTTP_200_OK)


class HealthView(APIView):
    """For uptime monitors and the platform health check: 200 when the app can reach its database, 503 when not."""
    permission_classes = [AllowAny]
    throttle_classes = []

    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute('SELECT 1')
        except Exception:
            logging.getLogger(__name__).exception('Health check could not reach the database')
            return Response({"status": "error", "database": "unavailable"}, status=status.HTTP_503_SERVICE_UNAVAILABLE)
        return Response({"status": "ok", "database": "ok"}, status=status.HTTP_200_OK)


class CityCountView(APIView):
    """Lightweight endpoint for getting city count without triggering any API calls."""
    def get(self, request):
        count = City.objects.count()
        return Response({"count": count}, status=status.HTTP_200_OK)

class CityDetailView(APIView):
    throttle_classes = [CityDataThrottle]

    def get(self, request, city_name):
        city_data = get_city(city_name)
        if city_data:
            return Response(city_data, status=status.HTTP_200_OK)
        return Response({"error": "City not found"}, status=status.HTTP_404_NOT_FOUND)

class CompareView(APIView):
    throttle_classes = [CompareThrottle]

    def post(self, request):
        city_names = request.data.get('cities', [])
        if not isinstance(city_names, list) or len(city_names) < 2 or len(city_names) > 3:
            return Response({"error": "Please provide 2 or 3 city names to compare"}, status=status.HTTP_400_BAD_REQUEST)
        
        comp_data = get_comparison_data(city_names)
        if len(comp_data) < 2:
            return Response({"error": "Could not find enough valid cities to compare"}, status=status.HTTP_404_NOT_FOUND)
            
        summary = generate_comparison_summary(comp_data)
        
        # Save history
        history = ComparisonHistory.objects.create(result={"summary": summary})
        city_objs = City.objects.filter(name__in=[c['name'] for c in comp_data])
        history.cities.set(city_objs)
        
        return Response({
            "cities": comp_data,
            "ai_summary": summary
        }, status=status.HTTP_200_OK)

class AIChatView(APIView):
    throttle_classes = [ChatBurstThrottle, ChatDailyThrottle]

    def post(self, request):
        import logging
        serializer = ChatRequestSerializer(data=request.data)
        if serializer.is_valid():
            message = serializer.validated_data['message']
            try:
                response_data = process_chat_message(message, serializer.validated_data.get('history'))
                
                # Save history
                UserQuery.objects.create(query=message, response=response_data)
                
                return Response(response_data, status=status.HTTP_200_OK)
            except Exception as e:
                logging.error(f"Error in AIChatView: {e}")
                # Return a graceful error response instead of crashing
                return Response({
                    "message": "I apologize, but I encountered an issue processing your request. Please try again.",
                    "intent": "general_question",
                    "data": {},
                    "recommendations": [],
                    "follow_up_questions": ["Suggest a city for my family", "Which city has the cleanest air?"]
                }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
class AuthVerifyView(APIView):
    """Verify the access code and issue a signed token for subsequent requests."""
    permission_classes = [AllowAny]

    def get_throttles(self):
        # Only guess attempts are throttled; the "is auth required" probe is not.
        return [AccessCodeThrottle()] if self.request.method == 'POST' else []

    def post(self, request):
        # No code configured = no protection
        if not settings.ACCESS_CODE:
            return Response({"valid": True, "token": "", "message": "No access code required"}, status=status.HTTP_200_OK)

        if code_matches(request.data.get('code', '')):
            return Response({"valid": True, "token": issue_token(), "message": "Access granted"}, status=status.HTTP_200_OK)

        return Response({"valid": False, "message": "Invalid access code"}, status=status.HTTP_401_UNAUTHORIZED)

    def get(self, request):
        """Report whether an access code is required and whether the caller's token already satisfies it."""
        requires_auth = bool(settings.ACCESS_CODE)
        authenticated = not requires_auth or request_has_valid_token(request)
        return Response({"required": requires_auth, "authenticated": authenticated}, status=status.HTTP_200_OK)
