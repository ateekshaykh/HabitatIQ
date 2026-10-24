from rest_framework import serializers
from .models import City, LivabilityMetrics, UserQuery, ComparisonHistory

class CitySerializer(serializers.ModelSerializer):
    class Meta:
        model = City
        fields = ['id', 'name', 'state', 'latitude', 'longitude']

class LivabilityMetricsSerializer(serializers.ModelSerializer):
    class Meta:
        model = LivabilityMetrics
        fields = ['aqi', 'avg_temperature', 'population', 'population_density', 'literacy_rate', 'crime_rate', 'violent_crime_rate', 'crime_basis', 'livability_score', 'updated_at', 'weather_updated_at']

class CityDetailSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    state = serializers.CharField()
    latitude = serializers.FloatField()
    longitude = serializers.FloatField()
    metrics = LivabilityMetricsSerializer()
    score_breakdown = serializers.DictField()
    ai_explanation = serializers.CharField()

class ChatRequestSerializer(serializers.Serializer):
    message = serializers.CharField(max_length=500)
    # The conversation so far (oldest first), so follow-up questions can refer to earlier cities.
    history = serializers.ListField(child=serializers.DictField(), required=False, max_length=12)

class ChatResponseSerializer(serializers.Serializer):
    message = serializers.CharField()
    intent = serializers.CharField()
    data = serializers.DictField()
    recommendations = serializers.ListField(child=serializers.DictField())
    follow_up_questions = serializers.ListField(child=serializers.CharField())
