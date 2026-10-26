"""
Seed command for creating cities.

Note: Metrics (AQI, temperature, population, literacy, crime) are fetched
dynamically from APIs on first request - no seeded metric data.
"""

from django.core.management.base import BaseCommand
from core.models import City


# Cities with coordinates - metrics fetched from APIs on first request
CITY_DATA = [
    {"name": "Mumbai", "state": "Maharashtra", "lat": 19.076, "lon": 72.8777},
    {"name": "Pune", "state": "Maharashtra", "lat": 18.5204, "lon": 73.8567},
    {"name": "Nashik", "state": "Maharashtra", "lat": 19.9975, "lon": 73.7898},
    {"name": "Bengaluru", "state": "Karnataka", "lat": 12.9716, "lon": 77.5946},
    {"name": "Delhi", "state": "Delhi", "lat": 28.7041, "lon": 77.1025},
    {"name": "Hyderabad", "state": "Telangana", "lat": 17.385, "lon": 78.4867},
    {"name": "Chennai", "state": "Tamil Nadu", "lat": 13.0827, "lon": 80.2707},
    {"name": "Jaipur", "state": "Rajasthan", "lat": 26.9124, "lon": 75.7873},
    {"name": "Chandigarh", "state": "Chandigarh", "lat": 30.7333, "lon": 76.7794},
    {"name": "Ahmedabad", "state": "Gujarat", "lat": 23.0225, "lon": 72.5714},
    {"name": "Indore", "state": "Madhya Pradesh", "lat": 22.7196, "lon": 75.8577},
    {"name": "Kochi", "state": "Kerala", "lat": 9.9312, "lon": 76.2673},
    {"name": "Bhopal", "state": "Madhya Pradesh", "lat": 23.2599, "lon": 77.4126},
    {"name": "Nagpur", "state": "Maharashtra", "lat": 21.1458, "lon": 79.0882},
    {"name": "Surat", "state": "Gujarat", "lat": 21.1702, "lon": 72.8311},
    {"name": "Lucknow", "state": "Uttar Pradesh", "lat": 26.8467, "lon": 80.9462},
    {"name": "Kolkata", "state": "West Bengal", "lat": 22.5726, "lon": 88.3639},
    {"name": "Patna", "state": "Bihar", "lat": 25.5941, "lon": 85.1376},
    {"name": "Ranchi", "state": "Jharkhand", "lat": 23.3441, "lon": 85.3095},
    {"name": "Raipur", "state": "Chhattisgarh", "lat": 21.2514, "lon": 81.6298},
    {"name": "Visakhapatnam", "state": "Andhra Pradesh", "lat": 17.6868, "lon": 83.2185},
    {"name": "Vijayawada", "state": "Andhra Pradesh", "lat": 16.5062, "lon": 80.6480},
    {"name": "Coimbatore", "state": "Tamil Nadu", "lat": 11.0168, "lon": 76.9558},
    {"name": "Madurai", "state": "Tamil Nadu", "lat": 9.9252, "lon": 78.1198},
    {"name": "Tiruchirappalli", "state": "Tamil Nadu", "lat": 10.7905, "lon": 78.7045},
    {"name": "Mysore", "state": "Karnataka", "lat": 12.2958, "lon": 76.6394},
    {"name": "Hubli", "state": "Karnataka", "lat": 15.3647, "lon": 75.1249},
    {"name": "Jamshedpur", "state": "Jharkhand", "lat": 22.8015, "lon": 86.1544},
    {"name": "Dhanbad", "state": "Jharkhand", "lat": 23.7957, "lon": 86.4304},
    {"name": "Dehradun", "state": "Uttarakhand", "lat": 30.3165, "lon": 78.0322},
    {"name": "Ghaziabad", "state": "Uttar Pradesh", "lat": 28.6692, "lon": 77.4538},
    {"name": "Faridabad", "state": "Haryana", "lat": 28.4089, "lon": 77.3176},
    {"name": "Meerut", "state": "Uttar Pradesh", "lat": 28.9845, "lon": 77.7084},
    {"name": "Agra", "state": "Uttar Pradesh", "lat": 27.1767, "lon": 78.0081},
    {"name": "Varanasi", "state": "Uttar Pradesh", "lat": 25.3176, "lon": 82.9739},
    {"name": "Prayagraj", "state": "Uttar Pradesh", "lat": 25.4358, "lon": 81.8264},
    {"name": "Srinagar", "state": "Jammu and Kashmir", "lat": 34.0837, "lon": 74.7973},
    {"name": "Jammu", "state": "Jammu and Kashmir", "lat": 32.7266, "lon": 74.8570},
    {"name": "Guwahati", "state": "Assam", "lat": 26.1445, "lon": 91.7362},
    {"name": "Siliguri", "state": "West Bengal", "lat": 26.7270, "lon": 88.3953},
    {"name": "Thiruvananthapuram", "state": "Kerala", "lat": 8.5241, "lon": 76.9366},
    {"name": "Kozhikode", "state": "Kerala", "lat": 11.2588, "lon": 75.7804},
    {"name": "Mangalore", "state": "Karnataka", "lat": 12.9141, "lon": 74.8560},
    {"name": "Ludhiana", "state": "Punjab", "lat": 30.9010, "lon": 75.8573},
    {"name": "Jalandhar", "state": "Punjab", "lat": 31.3260, "lon": 75.5762},
    {"name": "Amritsar", "state": "Punjab", "lat": 31.6340, "lon": 74.8723},
    {"name": "Bathinda", "state": "Punjab", "lat": 30.2115, "lon": 74.9455},
]


class Command(BaseCommand):
    help = (
        'Adds any missing cities (metrics are fetched from APIs on first request). '
        'Existing cities and their data are kept, so it is safe to run on every start.'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Delete every city, and its metrics, first. Only for a throwaway database.',
        )

    def handle(self, *args, **options):
        if options['reset']:
            self.stdout.write('Clearing existing city data...')
            City.objects.all().delete()

        self.stdout.write('Adding missing cities...')
        # One query for what exists and one write each for the new and the moved cities. A lookup and a write per city
        # took about 25 seconds against a remote database, which slowed every start.
        existing = {(city.name, city.state): city for city in City.objects.all()}
        to_create, to_update = [], []
        for data in CITY_DATA:
            city = existing.get((data['name'], data['state']))
            if city is None:
                to_create.append(City(name=data['name'], state=data['state'], latitude=data['lat'], longitude=data['lon']))
            elif (city.latitude, city.longitude) != (data['lat'], data['lon']):
                city.latitude, city.longitude = data['lat'], data['lon']
                to_update.append(city)

        City.objects.bulk_create(to_create)
        City.objects.bulk_update(to_update, ['latitude', 'longitude'])
        for city in to_create:
            self.stdout.write(self.style.SUCCESS(f'Created {city.name}'))
        created = len(to_create)

        self.stdout.write(self.style.SUCCESS(
            f'{created} cities added, {len(CITY_DATA) - created} already there ({len(CITY_DATA)} in total).'
        ))
        self.stdout.write('')
        self.stdout.write('Note: Metrics (AQI, temperature, population, literacy, crime)')
        self.stdout.write('will be fetched from APIs on first request.')