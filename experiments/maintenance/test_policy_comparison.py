import unittest
from batch import bootstrap_mean
from simulate import events, simulate
from policy_comparison import schedule, run_policy_experiment


class PolicyTests(unittest.TestCase):
    def test_hand_calculated_shortest_queue_and_long_job_cost(self):
        jobs = [(0, 10), (1, 30), (2, 2)]
        fcfs = schedule(jobs, 1, 'fcfs', 50)
        shortest = schedule(jobs, 1, 'shortest_available', 50)
        self.assertEqual([r['job_id'] for r in fcfs['trace']], [0, 1, 2])
        self.assertEqual([r['wait'] for r in fcfs['trace']], [0, 9, 38])
        self.assertEqual([r['job_id'] for r in shortest['trace']], [0, 2, 1])
        self.assertEqual([r['start'] for r in shortest['trace']], [0, 10, 12])
        self.assertEqual(shortest['metrics']['mean_wait_minutes_all_arrivals'], 6.33)
        self.assertEqual(shortest['metrics']['long_job_mean_wait_minutes'], 11)
        self.assertEqual(fcfs['metrics']['long_job_mean_wait_minutes'], 9)

    def test_no_lookahead_or_preemption_and_stable_ties(self):
        trace = schedule([(0, 30), (1, 1)], 1, 'shortest_available')['trace']
        self.assertEqual([r['start'] for r in trace], [0, 30])
        trace = schedule([(0, 10), (0, 10), (0, 10)], 2, 'shortest_available')['trace']
        self.assertEqual([(r['job_id'], r['technician'], r['start']) for r in trace], [(0, 0, 0), (1, 1, 0), (2, 0, 10)])
        # Historical simultaneous-arrival tie convention is duration, not caller order.
        self.assertEqual(schedule([(0, 30), (0, 2)], 1)['trace'][0]['job_id'], 1)

    def test_parallel_idle_jump_never_starts_a_job_before_arrival(self):
        trace = schedule([(10, 10), (10, 20), (11, 1)], 2, 'shortest_available')['trace']
        self.assertEqual([r['start'] for r in trace], [10, 10, 20])
        self.assertTrue(all(r['start'] >= r['arrival'] for r in trace))

    def test_fcfs_equals_original_and_every_job_has_valid_exclusive_service(self):
        for seed in range(5):
            jobs = events(seed)
            for n in (1, 2, 3):
                self.assertEqual(schedule(jobs, n)['baseline_metrics'], simulate(jobs, n))
                for policy in ('fcfs', 'shortest_available'):
                    trace = schedule(jobs, n, policy)['trace']
                    self.assertEqual(sorted(r['job_id'] for r in trace), list(range(40)))
                    for row in trace:
                        self.assertEqual((row['arrival'], row['duration']), jobs[row['job_id']])
                        self.assertGreaterEqual(row['wait'], 0)
                        self.assertAlmostEqual(row['end'] - row['start'], row['duration'])
                    for tech in range(n):
                        owned = [r for r in trace if r['technician'] == tech]
                        self.assertTrue(all(a['end'] <= b['start'] for a, b in zip(owned, owned[1:])))

    def test_shift_boundary_empty_and_finite_guards(self):
        result = schedule([(0, 10), (1, 10), (15, 1)], 1, horizon=15)['metrics']
        self.assertEqual((result['arrivals'], result['completed_in_shift'], result['unfinished_at_shift_end']), (2, 1, 1))
        self.assertEqual(result['utilization_in_shift'], 1)
        self.assertIsNone(schedule([], 1)['metrics']['long_job_mean_wait_minutes'])
        for args in [([(0, float('nan'))], 1), ([], True), ([(0, 1e308), (0, 1e308)], 1, 'fcfs', 1.5e308)]:
            with self.assertRaises(ValueError): schedule(*args)
        with self.assertRaises(ValueError): schedule([], 1, 'future')

    def test_paired_seed_arithmetic_and_configuration_order(self):
        report = run_policy_experiment([1, 0], [2, 1], 100)
        self.assertEqual(report, run_policy_experiment([0, 1], [1, 2], 100))
        for comparison in report['paired_changes']:
            n = comparison['technicians']
            for metric, actual in comparison['metrics'].items():
                differences = []
                for row in report['runs']:
                    scenarios = {r['policy']: r for r in row['scenarios'] if r['technicians'] == n}
                    differences.append(scenarios['shortest_available'][metric] - scenarios['fcfs'][metric])
                self.assertEqual(actual, bootstrap_mean(differences, 100))

    def test_bad_experiment_configuration_rejected(self):
        for args in [([0],), ([0, 0],), ([True, 1],), ([-1, 0],), ([0, 1], []), ([0, 1], [1, 1]), ([0, 1], [1], 99)]:
            with self.assertRaises(ValueError): run_policy_experiment(*args)
