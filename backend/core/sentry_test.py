# TEMPORARY: throwaway route to verify Sentry reaches production. Removed in the next commit.
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView


class SentryTestView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = []

    def get(self, request):
        raise RuntimeError('Sentry production verification error (backend)')
