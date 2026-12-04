import unittest
from unittest.mock import patch
from batch import run_batch
from service_variability import run_service_experiment, workloads


class ServiceVariabilityTests(unittest.TestCase):
    def test_arrival_pairing_and_duration_threshold(self):
        jobs = [(1, 10), (2, 24.999), (3, 25), (4, 40)]
        with patch('service_variability.events', return_value=jobs) as generator:
            variants = workloads(8)
        generator.assert_called_once_with(seed=8)
        self.assertIs(variants['uniform'], jobs)
        self.assertEqual(variants['constant'], [(1, 25), (2, 25), (3, 25), (4, 25)])
        self.assertEqual(variants['two_point'], [(1, 10), (2, 10), (3, 40), (4, 40)])

    def test_hand_calculated_wait_and_paired_changes(self):
        with patch('service_variability.events', return_value=[(0, 10), (0, 40)]):
            report = run_service_experiment([0, 1], [1, 2], 100)
        self.assertEqual([r['wait_minutes']['mean'] for r in report['summary']], [5, 0, 12.5, 0, 5, 0])
        change = report['paired_changes'][0]['wait_change_minutes']
        self.assertEqual(change, {'mean': 7.5, 'bootstrap_percentile_95': [7.5, 7.5]})

    def test_uniform_baseline_matches_existing_batch_and_order_invariance(self):
        report = run_service_experiment([3, 1, 2], [2, 1], 100)
        self.assertEqual(report, run_service_experiment([1, 2, 3], [1, 2], 100))
        baseline = run_batch([1, 2, 3], (1, 2), 100)
        self.assertEqual([{k: v for k, v in row.items() if k != 'model'}
                          for row in report['summary'] if row['model'] == 'uniform'], baseline['summary'])
        self.assertEqual([{'seed': row['seed'], 'scenarios': row['scenarios']}
                          for row in report['runs'] if row['model'] == 'uniform'], baseline['runs'])

    def test_invalid_configuration_rejected(self):
        for args in [([1], [1], 100), ([1, 1], [1], 100), ([-1, 1], [1], 100),
                     ([True, 1], [1], 100), ([0, 1], [], 100), ([0, 1], [1, 1], 100),
                     ([0, 1], [True], 100), ([0, 1], [1], 99)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                run_service_experiment(*args)


if __name__ == '__main__':
    unittest.main()
