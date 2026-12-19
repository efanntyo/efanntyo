import unittest
import math
import json
from unittest.mock import patch
from batch import bootstrap_mean, percentile, run_batch


class BatchTests(unittest.TestCase):
    def test_percentile_interpolation_and_endpoints(self):
        self.assertEqual(percentile([30, 0, 10, 20], .25), 7.5)
        self.assertEqual(percentile([30, 0], 0), 0)
        self.assertEqual(percentile([30, 0], 1), 30)

    def test_statistics_reject_nonfinite_boolean_and_nonnumeric_observations(self):
        for bad in (float('nan'), float('inf'), -float('inf'), True, False,
                    '1', None, 10**1000):
            for function in (lambda xs: percentile(xs, .5),
                             lambda xs: bootstrap_mean(xs, 100)):
                with self.subTest(value=repr(bad), function=function), self.assertRaises(ValueError):
                    function([1, bad])

    def test_percentile_probability_requires_finite_plain_number_in_range(self):
        for probability in (True, False, '0.5', None, float('nan'),
                            float('inf'), -.1, 1.1, 10**1000):
            with self.subTest(probability=repr(probability)), self.assertRaises(ValueError):
                percentile([0, 10], probability)

    def test_opposite_extreme_finite_values_interpolate_without_overflow(self):
        values = [-1e308, 1e308]
        for probability, expected in ((0, -1e308), (.25, -5e307),
                                      (.5, 0), (.75, 5e307), (1, 1e308)):
            with self.subTest(probability=probability):
                self.assertEqual(percentile(values, probability), expected)
        report = bootstrap_mean(values, 100)
        self.assertEqual(report['mean'], 0)
        self.assertTrue(all(math.isfinite(x) for x in report['bootstrap_percentile_95']))
        json.dumps(report, allow_nan=False)
        self.assertEqual(values, [-1e308, 1e308])

    def test_constant_data_has_zero_width_interval(self):
        self.assertEqual(bootstrap_mean([4, 4, 4], 100),
                         {'mean': 4, 'bootstrap_percentile_95': [4, 4]})

    def test_seed_level_pairing_not_independent_scenario_resampling(self):
        # Each seed adds a different workload effect, but capacity always removes 2 minutes.
        with patch('batch.events', side_effect=lambda seed: seed), patch('batch.simulate',
                side_effect=lambda seed, n: {'mean_wait_minutes_all_arrivals': 10 * seed - 2 * n}):
            report = run_batch([3, 1, 2], (2, 1), resamples=100)
        self.assertEqual(report['paired_comparisons'][0]['wait_reduction_minutes'],
                         {'mean': 2, 'bootstrap_percentile_95': [2, 2]})

    def test_order_invariance_and_actual_capacity(self):
        report = run_batch([3, 1, 2], resamples=100)
        self.assertEqual(report, run_batch([2, 3, 1], resamples=100))
        for row in report['runs']:
            waits = [s['mean_wait_minutes_all_arrivals'] for s in row['scenarios']]
            self.assertEqual(waits, sorted(waits, reverse=True))
            self.assertEqual({s['arrivals'] for s in row['scenarios']}, {40})

    def test_invalid_configuration(self):
        for seeds in [[1], [1, 1], [True, 2]]:
            with self.assertRaises(ValueError):
                run_batch(seeds, resamples=100)
        for counts in [(1,), (0, 1), (1, 1), (True, 2)]:
            with self.assertRaises(ValueError):
                run_batch([1, 2], counts, 100)
        for resamples in [0, 99, True]:
            with self.assertRaises(ValueError):
                bootstrap_mean([1, 2], resamples)
        with self.assertRaises(ValueError):
            percentile([], .5)


if __name__ == '__main__':
    unittest.main()
