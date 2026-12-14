import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from aging_policy import schedule_aging
from simulate import events

ROOT = Path(__file__).resolve().parent


class EstimateDispatchTests(unittest.TestCase):
    def test_wrong_estimate_changes_order_but_not_actual_repair_work(self):
        result = schedule_aging([(0, 10), (1, 30), (2, 2)], 1, estimates=[10, 1, 20])
        self.assertEqual([r['job_id'] for r in result['trace']], [0, 1, 2])
        self.assertEqual([r['start'] for r in result['trace']], [0, 10, 40])
        self.assertEqual([r['end'] for r in result['trace']], [10, 40, 42])
        self.assertEqual([r['estimated_duration'] for r in result['trace']], [10, 1, 20])
        self.assertEqual(result['metrics']['mean_wait_minutes_all_arrivals'], 15.67)
        self.assertEqual(result['metrics']['long_job_mean_wait_minutes'], 9)

    def test_perfect_estimates_reproduce_prior_traces_and_metrics(self):
        for seed in range(4):
            jobs = events(seed)
            for n in (1, 2, 3):
                for threshold in (0, 60, 120):
                    old = schedule_aging(jobs, n, threshold)
                    new = schedule_aging(jobs, n, threshold, estimates=(d for _, d in jobs))
                    self.assertEqual(old['metrics'], new['metrics'])
                    for row in new['trace']:
                        row.pop('estimated_duration')
                        if row['selection'] == 'shortest_estimated': row['selection'] = 'shortest_available'
                    self.assertEqual(old['trace'], new['trace'])

    def test_decisions_obey_estimate_only_priority_and_actual_nonoverlap(self):
        for seed in range(3):
            jobs = events(seed); estimates = [1 + (i * 17) % 31 for i in range(len(jobs))]
            for n in (1, 2, 3):
                remaining = set(range(len(jobs)))
                result = schedule_aging(jobs, n, estimates=estimates)
                for row in result['trace']:
                    eligible = [i for i in remaining if jobs[i][0] <= row['start']]
                    aged = [i for i in eligible if row['start'] - jobs[i][0] >= 60]
                    key = (lambda i: (jobs[i][0], estimates[i], i)) if aged else (lambda i: (estimates[i], jobs[i][0], i))
                    self.assertEqual(row['job_id'], min(aged or eligible, key=key))
                    self.assertEqual(row['end'], row['start'] + jobs[row['job_id']][1])
                    remaining.remove(row['job_id'])
                self.assertFalse(remaining)
                for tech in range(n):
                    rows = [r for r in result['trace'] if r['technician'] == tech]
                    self.assertTrue(all(a['end'] <= b['start'] for a,b in zip(rows, rows[1:])))

    def test_aged_tie_uses_estimate_and_no_preemption_or_lookahead(self):
        result = schedule_aging([(0, 10), (1, 30), (1, 2)], 1, 9, estimates=[10, 1, 20])
        self.assertEqual([r['job_id'] for r in result['trace']], [0, 1, 2])
        self.assertEqual(result['trace'][1]['selection'], 'aged_fcfs')
        result = schedule_aging([(0, 100), (1, 1)], 1, estimates=[1, 1])
        self.assertEqual([r['start'] for r in result['trace']], [0, 100])
        self.assertEqual(result['trace'][1]['wait'], 99)

    def test_estimate_domain_count_empty_and_original_inputs_preserved(self):
        jobs = [(0, 10)]; estimates = [2]
        schedule_aging(jobs, 1, estimates=estimates)
        self.assertEqual(jobs, [(0,10)]); self.assertEqual(estimates, [2])
        self.assertEqual(schedule_aging([], 1, estimates=[])['trace'], [])
        for value in [1, [], [1,2], [0], [-1], [True], ['2'], [float('nan')], [float('inf')]]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                schedule_aging(jobs, 1, estimates=value)
        # Even ignored horizon-boundary jobs need estimates aligned to original input IDs.
        with self.assertRaises(ValueError): schedule_aging([(480, 10)], 1, estimates=[])
        self.assertEqual(schedule_aging([(480,10)], 1, estimates=[2])['trace'], [])

    def test_real_hand_calculated_walkthrough_is_portable(self):
        with tempfile.TemporaryDirectory() as directory:
            run = subprocess.run([sys.executable, str(ROOT/'demo_estimates.py')], cwd=directory,
                                 capture_output=True, text=True, timeout=30)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(run.stdout, (ROOT/'estimates_demo_results.json').read_text())
        self.assertTrue(json.loads(run.stdout)['checks_passed'])
