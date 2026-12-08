import unittest
from unittest.mock import patch
from batch import run_batch
from arrival_sensitivity import run_arrival_experiment, workloads


class ArrivalSensitivityTests(unittest.TestCase):
    def test_exact_mapping_preserves_service_order_and_window_boundaries(self):
        jobs = [(12 * i, 10 + i / 2) for i in range(40)]
        with patch('arrival_sensitivity.events', return_value=jobs) as generator:
            variants = workloads(8)
        generator.assert_called_once_with(seed=8)
        self.assertIs(variants['uniform'], jobs)
        self.assertEqual([a for a, _ in variants['regular']], list(range(6, 480, 12)))
        self.assertEqual([variants['two_bursts'][i][0] for i in [0, 19, 20, 39]], [90, 147, 330, 387])
        for model in variants.values():
            self.assertEqual([d for _, d in model], [d for _, d in jobs])
            self.assertEqual(sum(d for _, d in model), sum(d for _, d in jobs))

    def test_hand_calculated_queue_and_seed_paired_changes(self):
        with patch('arrival_sensitivity.events', return_value=[(0, 10)] * 40):
            report = run_arrival_experiment([0, 1], [1, 2], 100)
        self.assertEqual([r['wait_minutes']['mean'] for r in report['summary']], [195, 95, 0, 0, 195, 95])
        self.assertEqual(report['paired_changes'][0]['wait_change_minutes'],
                         {'mean': -195, 'bootstrap_percentile_95': [-195, -195]})
        self.assertEqual(report['common_service_totals']['mean_minutes'], 400)

    def test_uniform_matches_independent_batch_and_input_order_does_not_change_report(self):
        report = run_arrival_experiment([3, 1, 2], [2, 1], 100)
        self.assertEqual(report, run_arrival_experiment([1, 2, 3], [1, 2], 100))
        baseline = run_batch([1, 2, 3], (1, 2), 100)
        self.assertEqual([{k: v for k, v in row.items() if k != 'model'}
                          for row in report['summary'] if row['model'] == 'uniform'], baseline['summary'])
        self.assertEqual([{'seed': row['seed'], 'scenarios': row['scenarios']}
                          for row in report['runs'] if row['model'] == 'uniform'], baseline['runs'])
        for seed in [1, 2, 3]:
            totals = [r['service_total_minutes'] for r in report['runs'] if r['seed'] == seed]
            self.assertEqual(len(set(totals)), 1)

    def test_invalid_configuration_and_out_of_protocol_arrivals_fail(self):
        for args in [([1], [1], 100), ([1, 1], [1], 100), ([-1, 1], [1], 100),
                     ([True, 1], [1], 100), ([0, 1], [], 100), ([0, 1], [1, 1], 100),
                     ([0, 1], [True], 100), ([0, 1], [1], 99)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                run_arrival_experiment(*args)
        for jobs in [[(0, 10)] * 39, [(480, 10)] * 40, [(float('nan'), 10)] * 40]:
            with patch('arrival_sensitivity.events', return_value=jobs), self.assertRaises(ValueError):
                workloads(0)
