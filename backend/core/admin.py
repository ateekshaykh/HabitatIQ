from django.contrib import admin
from .models import City, LivabilityMetrics, UserQuery, ComparisonHistory

@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ('name', 'state', 'latitude', 'longitude')
    search_fields = ('name', 'state')

@admin.register(LivabilityMetrics)
class LivabilityMetricsAdmin(admin.ModelAdmin):
    list_display = ('city', 'livability_score', 'aqi', 'avg_temperature', 'population', 'population_density', 'literacy_rate', 'crime_rate', 'violent_crime_rate', 'crime_basis', 'updated_at')
    search_fields = ('city__name', 'city__state')

@admin.register(UserQuery)
class UserQueryAdmin(admin.ModelAdmin):
    list_display = ('query', 'timestamp')
    search_fields = ('query',)

@admin.register(ComparisonHistory)
class ComparisonHistoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'timestamp')
