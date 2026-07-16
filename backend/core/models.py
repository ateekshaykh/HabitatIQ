from django.db import models

class City(models.Model):
    name = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    latitude = models.FloatField()
    longitude = models.FloatField()
    
    class Meta:
        unique_together = ('name', 'state')
        verbose_name_plural = 'cities'
    
    def __str__(self):
        return f"{self.name}, {self.state}"

class LivabilityMetrics(models.Model):
    city = models.OneToOneField(City, on_delete=models.CASCADE, related_name='metrics')
    aqi = models.IntegerField()  # 20-400
    avg_temperature = models.FloatField()  # 15-40
    population_density = models.IntegerField()  # 100-30000
    literacy_rate = models.FloatField()  # 65-95
    crime_rate = models.FloatField()  # 100-1500 per 100k
    livability_score = models.IntegerField(default=0)  # 0-100
    updated_at = models.DateTimeField(auto_now=True)

class UserQuery(models.Model):
    query = models.TextField()
    response = models.JSONField()
    timestamp = models.DateTimeField(auto_now_add=True)

class ComparisonHistory(models.Model):
    cities = models.ManyToManyField(City)
    result = models.JSONField()
    timestamp = models.DateTimeField(auto_now_add=True)
