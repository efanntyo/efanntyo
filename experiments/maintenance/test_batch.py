import unittest
from unittest.mock import patch
from batch import bootstrap_mean, percentile, run_batch


class BatchTests(unittest.TestCase):
    def test_percentile_interpolation_and_endpoints(self):
        self.assertEqual(percentile([30, 0, 10, 20], .25), 7.5)
        self.assertEqual(percentile([30, 0], 0), 0)
        self.assertEqual(percentile([30, 0], 1), 30)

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
