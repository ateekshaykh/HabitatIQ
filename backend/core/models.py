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
    population = models.IntegerField(null=True, blank=True)  # 2011 Census count; empty until the city's area is verified
    population_density = models.IntegerField()  # people per km2 over the municipal area
    literacy_rate = models.FloatField()  # 65-95
    # Cases registered under IPC/BNS per 100k people (NCRB, 2024): everyday crime as well as serious crime.
    crime_rate = models.FloatField()
    # Serious violent crime per 100k: NCRB's violent-crime heads without simple hurt, which NCRB added to its 2024
    # violent total. Empty for a city outside the embedded dataset, which is then scored on crime_rate alone.
    violent_crime_rate = models.FloatField(null=True, blank=True)
    # What crime_rate and violent_crime_rate were measured over: NCRB's own city figure, the city's police unit over
    # its agglomeration population, or the whole district (not a city rate).
    crime_basis = models.CharField(max_length=20, default='published')
    livability_score = models.IntegerField(default=0)  # 0-100
    updated_at = models.DateTimeField(auto_now=True)
    # When air quality and temperature were last fetched live. Empty while they are fallback defaults, so those
    # are retried instead of being treated as fresh.
    weather_updated_at = models.DateTimeField(null=True, blank=True)

class UserQuery(models.Model):
    query = models.TextField()
    response = models.JSONField()
    timestamp = models.DateTimeField(auto_now_add=True)

class ComparisonHistory(models.Model):
    cities = models.ManyToManyField(City)
    result = models.JSONField()
    timestamp = models.DateTimeField(auto_now_add=True)
