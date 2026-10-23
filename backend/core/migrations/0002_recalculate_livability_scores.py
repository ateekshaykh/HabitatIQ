from django.db import migrations


def recalculate_scores(apps, schema_editor):
    """Scores are now a smooth function of each value, so recompute the ones stored from the old step bands."""
    from services.scoring_engine import calculate_livability_score

    LivabilityMetrics = apps.get_model('core', 'LivabilityMetrics')
    for metrics in LivabilityMetrics.objects.all():
        # Rows that never got real data (all zeros) are filled in on first request, so leave them alone.
        if not (metrics.aqi and metrics.population_density and metrics.literacy_rate and metrics.crime_rate):
            continue
        metrics.livability_score = calculate_livability_score(metrics)['final_score']
        metrics.save(update_fields=['livability_score'])


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0001_initial'),
    ]

    operations = [
        # Nothing to undo: the old scores can be recomputed from the same metrics by the previous code.
        migrations.RunPython(recalculate_scores, migrations.RunPython.noop),
    ]
