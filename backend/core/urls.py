from django.urls import path, re_path
from .views import CityListView, CityCountView, CityDetailView, CompareView, AIChatView, AuthVerifyView, HealthView
from .sentry_test import SentryTestView  # TEMPORARY

urlpatterns = [
    # Handle both with and without trailing slash
    re_path(r'^cities/?$', CityListView.as_view(), name='city-list'),
    re_path(r'^cities/count/?$', CityCountView.as_view(), name='city-count'),
    re_path(r'^city/(?P<city_name>[^/]+)/?$', CityDetailView.as_view(), name='city-detail'),
    re_path(r'^compare/?$', CompareView.as_view(), name='compare'),
    re_path(r'^ai/chat/?$', AIChatView.as_view(), name='ai-chat'),
    re_path(r'^_sentry-test/?$', SentryTestView.as_view()),  # TEMPORARY
    re_path(r'^health/?$', HealthView.as_view(), name='health'),
    re_path(r'^auth/verify/?$', AuthVerifyView.as_view(), name='auth-verify'),
]
