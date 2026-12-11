import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from aging_policy import POLICY, run_aging_experiment, schedule_aging
from demo_aging import ROOT, verify
from policy_comparison import digest, schedule, METRICS
from simulate import events
from batch import bootstrap_mean


class AgingPolicyTests(unittest.TestCase):
    def test_hand_calculated_aging_boundary_and_shortest_fallback(self):
        jobs = [(0, 10), (1, 30), (2, 2)]
        aged = schedule_aging(jobs, 1, 9)
        self.assertEqual([r['job_id'] for r in aged['trace']], [0, 1, 2])
        self.assertEqual([r['wait'] for r in aged['trace']], [0, 9, 38])
        self.assertEqual(aged['trace'][1]['selection'], 'aged_fcfs')
        later = schedule_aging(jobs, 1, 10)
        self.assertEqual([r['job_id'] for r in later['trace']], [0, 2, 1])
        self.assertEqual(later['trace'][1]['selection'], 'shortest_available')
        self.assertEqual(later['metrics']['aged_dispatches'], 1)

    def test_zero_and_large_threshold_match_existing_controls(self):
        for seed in (0, 1, 2):
            for n in (1, 2, 3):
                for threshold, policy in ((0, 'fcfs'), (1e6, 'shortest_available')):
                    result = schedule_aging(events(seed), n, threshold)
                    trace = [{k: v for k, v in row.items() if k != 'selection'} for row in result['trace']]
                    self.assertEqual(trace, schedule(events(seed), n, policy)['trace'])
                    metrics = {k: v for k, v in result['metrics'].items() if k != 'aged_dispatches'}
                    self.assertEqual(metrics, schedule(events(seed), n, policy)['metrics'])

    def test_all_dispatches_obey_priority_and_preserve_physical_work(self):
        for seed in range(5):
            jobs = events(seed)
            for n in (1, 2, 3):
                result = schedule_aging(jobs, n)
                remaining = set(range(len(jobs)))
                for row in result['trace']:
                    eligible = [i for i in remaining if jobs[i][0] <= row['start']]
                    aged = [i for i in eligible if row['start'] - jobs[i][0] >= 60]
                    key = (lambda i: (jobs[i][0], jobs[i][1], i)) if aged else (lambda i: (jobs[i][1], jobs[i][0], i))
                    self.assertEqual(row['job_id'], min(aged or eligible, key=key))
                    remaining.remove(row['job_id'])
                    self.assertEqual((row['arrival'], row['duration']), jobs[row['job_id']])
                    self.assertEqual(row['wait'], row['start'] - row['arrival'])
                    self.assertEqual(row['end'], row['start'] + row['duration'])
                self.assertFalse(remaining)
                for tech in range(n):
                    rows = [r for r in result['trace'] if r['technician'] == tech]
                    self.assertTrue(all(a['end'] <= b['start'] for a, b in zip(rows, rows[1:])))

    def test_no_preemption_lookahead_or_sixty_minute_deadline_claim(self):
        rows = schedule_aging([(0, 100), (1, 30)], 1, 60)['trace']
        self.assertEqual([r['start'] for r in rows], [0, 100])
        self.assertEqual(rows[1]['wait'], 99)
        rows = schedule_aging([(10, 10), (10, 20), (11, 1)], 2)['trace']
        self.assertEqual([r['start'] for r in rows], [10, 10, 20])
        ties = schedule_aging([(0, 10)] * 3, 2, 0)['trace']
        self.assertEqual([(r['job_id'], r['technician']) for r in ties], [(0, 0), (1, 1), (2, 0)])

    def test_empty_boundary_and_invalid_domains(self):
        self.assertEqual(schedule_aging([], 1)['trace'], [])
        result = schedule_aging([(0, 10), (1, 10), (15, 1)], 1, horizon=15)['metrics']
        self.assertEqual((result['arrivals'], result['completed_in_shift'], result['utilization_in_shift']), (2, 1, 1))
        for value in (True, -1, float('nan'), float('inf'), '60'):
            with self.assertRaises(ValueError): schedule_aging([], 1, value)
        for jobs, n in [([(0, 0)], 1), ([(float('nan'), 10)], 1), ([], True), ([], 0)]:
            with self.assertRaises(ValueError): schedule_aging(jobs, n)
        with self.assertRaises(ValueError): schedule_aging([(0, 1e308), (0, 1e308)], 1, horizon=1.5e308)

    def test_paired_arithmetic_and_configuration_validation(self):
        actual = run_aging_experiment([1, 0], [2, 1], 100)
        self.assertEqual(actual, run_aging_experiment([0, 1], [1, 2], 100))
        for comparison in actual['paired_changes']:
            for m in METRICS:
                delta = []
                for row in actual['runs']:
                    values = {r['policy']: r[m] for r in row['scenarios'] if r['technicians'] == comparison['technicians']}
                    delta.append(values[POLICY] - values[comparison['baseline_policy']])
                self.assertEqual(comparison['metrics'][m], bootstrap_mean(delta, 100))
        for args in [([0],), ([0, 0],), ([True, 1],), ([0, 1], []), ([0, 1], [1], 99), ([0, 1], [1], 100, -1)]:
            with self.assertRaises(ValueError): run_aging_experiment(*args)

    def test_saved_evidence_corruption_and_baseline_drift_fail(self):
        expected = json.loads((ROOT / 'aging_results.json').read_text())
        baseline = json.loads((ROOT / 'policy_comparison_results.json').read_text())
        corrupt = copy.deepcopy(expected); corrupt['runs'][0]['scenarios'][-1]['trace_sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'aging report differs'): verify(corrupt, expected, baseline)
        corrupt = copy.deepcopy(baseline); corrupt['runs'][0]['seed'] = 300
        with self.assertRaisesRegex(ValueError, 'earlier policy baseline'): verify(expected, expected, corrupt)

    def test_real_demo_is_portable_and_matches_saved_output(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run([sys.executable, str(ROOT / 'demo_aging.py')], cwd=directory,
                                    capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, (ROOT / 'aging_demo_results.json').read_text())
        self.assertEqual(json.loads(result.stdout)['scenario_count'], 270)
