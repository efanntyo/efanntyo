import unittest
from unittest.mock import patch
from batch import run_batch
from sensitivity import run_sensitivity
from simulate import events


class SensitivityTests(unittest.TestCase):
    def test_hand_calculated_paired_change_and_single_workload_per_capacity_group(self):
        with patch('sensitivity.events', side_effect=lambda seed, count: [(0, 10)] * count) as generator:
            r = run_sensitivity([1, 2], [2, 4], [1, 2], baseline_count=2, resamples=100)
        self.assertEqual(generator.call_count, 4)
        self.assertEqual([x['wait_minutes']['mean'] for x in r['summary']], [5, 0, 15, 5])
        self.assertEqual([x['mean_wait_change_minutes'] for x in r['paired_changes']], [
            {'mean': 10, 'bootstrap_percentile_95': [10, 10]},
            {'mean': 5, 'bootstrap_percentile_95': [5, 5]}])

    def test_40_job_baseline_matches_existing_batch(self):
        r = run_sensitivity([1, 2, 3], resamples=100)
        baseline = run_batch([1, 2, 3], resamples=100)
        self.assertEqual([{k: v for k, v in row.items() if k != 'job_count'}
                          for row in r['summary'] if row['job_count'] == 40], baseline['summary'])
        self.assertEqual([{'seed': row['seed'], 'scenarios': row['scenarios']}
                          for row in r['runs'] if row['job_count'] == 40], baseline['runs'])

    def test_nested_workloads_and_order_invariance(self):
        self.assertTrue(set(events(seed=7, count=20)) <= set(events(seed=7, count=40)))
        self.assertEqual(run_sensitivity([2, 1], [20, 40], [2, 1], resamples=100),
                         run_sensitivity([1, 2], [40, 20], [1, 2], resamples=100))

    def test_invalid_experiment_rejected(self):
        for kwargs in [{'seeds': [1]}, {'seeds': [1, 1]}, {'seeds': [True, 2]}, {'seeds': [-1, 1]},
                       {'job_counts': [0, 40]}, {'job_counts': [40, 40]}, {'technicians': []},
                       {'baseline_count': 99}, {'resamples': 99}]:
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                run_sensitivity(**kwargs)


if __name__ == '__main__':
    unittest.main()
