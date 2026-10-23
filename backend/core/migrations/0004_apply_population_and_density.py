from django.db import migrations

# City -> (2011 Census population, population per km2 over the municipal area). Cities without a verified municipal
# area keep their earlier density and have no population. Frozen here so the migration never changes after the fact.
CITY_GEOGRAPHY = {
    "Mumbai": (12442373, 20620),
    "Pune": (3124458, 12807),
    "Nashik": (1486053, 5566),
    "Bengaluru": (8443675, 11395),
    "Delhi": (16787941, 11313),
    "Hyderabad": (6809970, 10477),
    "Chennai": (6748026, 15840),
    "Jaipur": (3046163, 6285),
    "Chandigarh": (1055450, 9258),
    "Ahmedabad": (5577940, 11045),
    "Indore": (1964086, 7301),
    "Kochi": (677381, 7139),
    "Bhopal": (1798218, 3884),
    "Nagpur": (2405421, 11052),
    "Surat": (4467797, 13683),
    "Lucknow": (2817105, 7008),
    "Kolkata": (4496694, 21820),
    "Patna": (1684222, 15421),
    "Ranchi": (1073427, 6130),
    "Raipur": (None, 4100),
    "Visakhapatnam": (1728128, 3365),
    "Vijayawada": (1034358, 16716),
    "Coimbatore": (1050721, 9950),
    "Madurai": (1017865, 6879),
    "Tiruchirappalli": (847387, 5067),
    "Mysore": (920550, 3219),
    "Hubli": (943788, 4665),
    "Jamshedpur": (None, 2100),
    "Dhanbad": (1162472, 4227),
    "Dehradun": (569578, 8817),
    "Ghaziabad": (1648643, 7851),
    "Faridabad": (1414050, 6932),
    "Meerut": (1305429, 9200),
    "Agra": (1585704, 13105),
    "Varanasi": (1198491, 14616),
    "Prayagraj": (None, 2800),
    "Srinagar": (1180570, 4016),
    "Jammu": (None, 3500),
    "Guwahati": (962334, 4439),
    "Siliguri": (None, 3200),
    "Thiruvananthapuram": (957730, 4457),
    "Kozhikode": (609224, 5138),
    "Mangalore": (None, 4800),
    "Ludhiana": (1618879, 5222),
    "Jalandhar": (868929, 7556),
    "Amritsar": (1159227, 8340),
    "Bathinda": (None, 3800),
}


def apply_population_and_density(apps, schema_editor):
    from services.scoring_engine import calculate_livability_score

    LivabilityMetrics = apps.get_model('core', 'LivabilityMetrics')
    for metrics in LivabilityMetrics.objects.select_related('city'):
        geography = CITY_GEOGRAPHY.get(metrics.city.name)
        if geography is None:
            continue
        population, density = geography
        metrics.population = population
        if population is not None:
            metrics.population_density = density
        # Density is part of the score, so recompute it for rows that already hold real data.
        if metrics.aqi and metrics.literacy_rate and metrics.crime_rate:
            metrics.livability_score = calculate_livability_score(metrics)['final_score']
        metrics.save(update_fields=['population', 'population_density', 'livability_score'])


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0003_livabilitymetrics_population'),
    ]

    operations = [
        # Nothing to undo: the old densities were rough district-level figures and are not worth restoring.
        migrations.RunPython(apply_population_and_density, migrations.RunPython.noop),
    ]
