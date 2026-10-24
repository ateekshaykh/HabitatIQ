from types import SimpleNamespace

from django.test import SimpleTestCase

from services import scoring_engine as se


def metrics(aqi=50, avg_temperature=24, population_density=4000, literacy_rate=88, crime_rate=250, violent_crime_rate=None):
    return SimpleNamespace(
        aqi=aqi, avg_temperature=avg_temperature, population_density=population_density,
        literacy_rate=literacy_rate, crime_rate=crime_rate, violent_crime_rate=violent_crime_rate,
    )


def frange(start, stop, step):
    value = start
    while value <= stop:
        yield round(value, 6)
        value += step


# (function, anchors, maximum points)
PARAMETERS = {
    'aqi': (se.calculate_aqi_score, se.AQI_ANCHORS, 30),
    'registered crime': (se.calculate_registered_crime_score, se.REGISTERED_CRIME_ANCHORS, 25),
    'violent crime': (se.calculate_violent_crime_score, se.SERIOUS_VIOLENT_CRIME_ANCHORS, 25),
    'literacy': (se.calculate_literacy_score, se.LITERACY_ANCHORS, 20),
    'temperature': (se.calculate_temperature_score, se.TEMPERATURE_ANCHORS, 15),
    'density': (se.calculate_density_score, se.DENSITY_ANCHORS, 10),
}


class ParameterScoringTests(SimpleTestCase):
    def test_each_anchor_scores_exactly_its_points(self):
        for name, (score, anchors, _max) in PARAMETERS.items():
            for value, points in anchors:
                with self.subTest(parameter=name, value=value):
                    self.assertEqual(score(value), points)

    def test_scores_stay_flat_beyond_the_outermost_anchors(self):
        for name, (score, anchors, _max) in PARAMETERS.items():
            with self.subTest(parameter=name):
                self.assertEqual(score(anchors[0][0] - 1000), anchors[0][1])
                self.assertEqual(score(anchors[-1][0] + 100000), anchors[-1][1])

    def test_scores_never_leave_zero_to_their_maximum(self):
        for name, (score, _anchors, maximum) in PARAMETERS.items():
            for value in (-50, 0, 1, 49.9, 120, 999, 25000, 10 ** 6):
                with self.subTest(parameter=name, value=value):
                    self.assertGreaterEqual(score(value), 0)
                    self.assertLessEqual(score(value), maximum)

    def test_a_tiny_change_never_makes_the_score_jump(self):
        """The old bands jumped by 3 to 5 points at an edge (literacy 90.0 to 90.1 was 17 to 20)."""
        sweeps = {
            'aqi': (se.calculate_aqi_score, frange(0, 400, 1)),
            'registered crime': (se.calculate_registered_crime_score, frange(0, 1500, 1)),
            'violent crime': (se.calculate_violent_crime_score, frange(0, 120, 0.1)),
            'literacy': (se.calculate_literacy_score, frange(30, 100, 0.1)),
            'temperature': (se.calculate_temperature_score, frange(-5, 50, 0.1)),
            'density': (se.calculate_density_score, frange(0, 30000, 10)),
        }
        for name, (score, values) in sweeps.items():
            values = list(values)
            worst = max(abs(score(b) - score(a)) for a, b in zip(values, values[1:]))
            with self.subTest(parameter=name):
                self.assertLessEqual(worst, 0.25)

    def test_the_old_band_edges_no_longer_jump(self):
        self.assertLess(abs(se.calculate_literacy_score(90.1) - se.calculate_literacy_score(90.0)), 0.2)
        self.assertLess(abs(se.calculate_crime_score(301) - se.calculate_crime_score(299)), 0.2)
        self.assertLess(abs(se.calculate_aqi_score(51) - se.calculate_aqi_score(50)), 0.2)
        self.assertLess(abs(se.calculate_density_score(5001) - se.calculate_density_score(5000)), 0.2)

    def test_the_direction_of_each_parameter_is_right(self):
        # Lower is better: air quality, crime, density.
        for score in (se.calculate_aqi_score, se.calculate_registered_crime_score, se.calculate_violent_crime_score,
                      se.calculate_crime_score, se.calculate_density_score):
            values = [score(v) for v in (0, 50, 100, 200, 400, 1000, 5000, 30000)]
            self.assertEqual(values, sorted(values, reverse=True))
        # Higher is better: literacy.
        values = [se.calculate_literacy_score(v) for v in (40, 55, 65, 75, 85, 95, 100)]
        self.assertEqual(values, sorted(values))

    def test_temperature_peaks_in_the_comfortable_range_and_falls_on_both_sides(self):
        for temp in (20, 24, 28):
            self.assertEqual(se.calculate_temperature_score(temp), 15)
        cold = [se.calculate_temperature_score(t) for t in (19, 15, 10, 0)]
        hot = [se.calculate_temperature_score(t) for t in (29, 33, 38, 45)]
        self.assertEqual(cold, sorted(cold, reverse=True))
        self.assertEqual(hot, sorted(hot, reverse=True))
        self.assertLess(cold[0], 15)
        self.assertLess(hot[0], 15)

    def test_points_have_at_most_one_decimal(self):
        for value in (33.333, 71.7777, 123.456, 88.8):
            for name, (score, _anchors, _max) in PARAMETERS.items():
                points = score(value)
                with self.subTest(parameter=name, value=value):
                    self.assertEqual(points, round(points, 1))


class CrimeScoringTests(SimpleTestCase):
    def test_a_city_at_the_ncrb_metro_average_earns_fifteen_points(self):
        self.assertEqual(se.calculate_registered_crime_score(se.NCRB_METRO_AVG_REGISTERED_CRIME), 15)
        self.assertEqual(se.calculate_violent_crime_score(se.NCRB_METRO_AVG_SERIOUS_VIOLENT_CRIME), 15)
        self.assertEqual(se.calculate_crime_score(se.NCRB_METRO_AVG_REGISTERED_CRIME, se.NCRB_METRO_AVG_SERIOUS_VIOLENT_CRIME), 15)

    def test_the_anchors_follow_the_two_constants(self):
        for average, anchors in ((se.NCRB_METRO_AVG_REGISTERED_CRIME, se.REGISTERED_CRIME_ANCHORS),
                                 (se.NCRB_METRO_AVG_SERIOUS_VIOLENT_CRIME, se.SERIOUS_VIOLENT_CRIME_ANCHORS)):
            self.assertEqual([points for _value, points in anchors], [points for _multiple, points in se.CRIME_MULTIPLES])
            for (value, _points), (multiple, _p) in zip(anchors, se.CRIME_MULTIPLES):
                self.assertAlmostEqual(value, average * multiple, delta=0.06)

    def test_the_crime_score_is_the_average_of_the_two_scores(self):
        registered = se.calculate_registered_crime_score(1111.4)
        violent = se.calculate_violent_crime_score(24.1)
        self.assertEqual(se.calculate_crime_score(1111.4, 24.1), round((registered + violent) / 2, 1))
        # Everyday crime is very high there but serious violence is not, so the hybrid sits between the two.
        self.assertGreater(se.calculate_crime_score(1111.4, 24.1), registered)
        self.assertLess(se.calculate_crime_score(1111.4, 24.1), violent)

    def test_a_city_without_a_violent_figure_is_scored_on_registered_crime_alone(self):
        self.assertEqual(se.calculate_crime_score(300), se.calculate_registered_crime_score(300))
        self.assertEqual(se.calculate_crime_score(300, None), se.calculate_registered_crime_score(300))

    def test_the_breakdown_reports_both_parts(self):
        both = se.get_score_breakdown(metrics(crime_rate=400, violent_crime_rate=40))
        self.assertEqual(both['crime_registered_score'], se.calculate_registered_crime_score(400))
        self.assertEqual(both['crime_violent_score'], se.calculate_violent_crime_score(40))
        self.assertEqual(both['crime_score'], se.calculate_crime_score(400, 40))
        alone = se.get_score_breakdown(metrics(crime_rate=400))
        self.assertIsNone(alone['crime_violent_score'])
        self.assertEqual(alone['crime_score'], alone['crime_registered_score'])


class FinalScoreTests(SimpleTestCase):
    def test_final_score_is_the_rounded_sum_of_the_parameter_points(self):
        for m in (metrics(), metrics(aqi=130, crime_rate=620), metrics(literacy_rate=91.5, population_density=5600, crime_rate=280)):
            result = se.calculate_livability_score(m)
            parts = result['breakdown']['weighted_scores'].values()
            self.assertEqual(result['final_score'], int(sum(parts) + 0.5 + 1e-9))

    def test_final_score_stays_between_zero_and_one_hundred(self):
        best = se.calculate_livability_score(metrics(aqi=0, crime_rate=0, literacy_rate=100, avg_temperature=24, population_density=0))
        worst = se.calculate_livability_score(metrics(aqi=500, crime_rate=5000, literacy_rate=0, avg_temperature=60, population_density=90000))
        self.assertEqual(best['final_score'], 100)
        # Air quality bottoms out at 0 points; crime, literacy, temperature and density keep a floor of 2.
        self.assertEqual(worst['final_score'], 0 + 2 + 2 + 2 + 2)

    def test_a_small_change_in_one_value_moves_the_final_score_by_at_most_a_point(self):
        before = se.calculate_livability_score(metrics(literacy_rate=89.9))['final_score']
        after = se.calculate_livability_score(metrics(literacy_rate=90.1))['final_score']
        self.assertLessEqual(abs(after - before), 1)

    def test_breakdown_still_reports_strengths_and_weaknesses(self):
        result = se.calculate_livability_score(metrics(aqi=20, crime_rate=50, literacy_rate=97, population_density=90000))
        breakdown = result['breakdown']
        self.assertIn('Air Quality', breakdown['strengths'])
        self.assertIn('Crowding (Density)', breakdown['weaknesses'])
        for key in ('aqi_score', 'crime_score', 'literacy_score', 'temperature_score', 'density_score', 'weighted_scores'):
            self.assertIn(key, breakdown)
