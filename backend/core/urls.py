from django.urls import path
from .views import CityListView, CityCountView, CityDetailView, CompareView, AIChatView

urlpatterns = [
    path('cities/', CityListView.as_view(), name='city-list'),
    path('cities/count/', CityCountView.as_view(), name='city-count'),
    path('city/<str:city_name>/', CityDetailView.as_view(), name='city-detail'),
    path('compare/', CompareView.as_view(), name='compare'),
    path('ai/chat/', AIChatView.as_view(), name='ai-chat'),
]
