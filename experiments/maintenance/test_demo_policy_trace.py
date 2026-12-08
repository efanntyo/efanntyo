import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from demo_policy_trace import ROOT, compare_traces, inspect
from policy_comparison import POLICIES, digest, schedule
from simulate import events


class TraceWalkthroughTests(unittest.TestCase):
    def test_default_compact_example_and_most_delayed_identity(self):
        result = inspect()
        expected = json.loads((ROOT / 'policy_trace_demo_results.json').read_text())
        compact = {k: v for k, v in result.items() if k not in ('jobs', 'raw_traces')}
        self.assertEqual(compact, expected)
        self.assertEqual(result['most_delayed_job']['job_id'], 16)
        self.assertAlmostEqual(result['most_delayed_job']['wait_change_minutes'], 259.841146)
        self.assertEqual(len(result['jobs']), 40)
        self.assertEqual(result['most_delayed_job'], max(result['jobs'], key=lambda r: (r['wait_change_minutes'], -r['job_id'])))

    def test_full_cli_from_another_directory_exposes_saved_raw_traces(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run([sys.executable, str(ROOT / 'demo_policy_trace.py'), '--full', '--seed', '1', '--technicians', '3'],
                                    cwd=directory, capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)
        full = json.loads(result.stdout)
        saved = next(r for r in json.loads((ROOT / 'policy_comparison_results.json').read_text())['runs'] if r['seed'] == 1)
        self.assertEqual(len(full['jobs']), 40)
        for policy in POLICIES:
            row = next(r for r in saved['scenarios'] if r['policy'] == policy and r['technicians'] == 3)
            self.assertEqual(digest(full['raw_traces'][policy]), row['trace_sha256'])

    def inputs(self):
        jobs = events(0)
        results = {p: schedule(jobs, 2, p) for p in POLICIES}
        record = next(r for r in json.loads((ROOT / 'policy_comparison_results.json').read_text())['runs'] if r['seed'] == 0)
        return jobs, results, record

    def test_workload_or_saved_metric_or_trace_drift_is_rejected(self):
        jobs, results, record = self.inputs()
        changed = list(jobs); changed[0] = (jobs[0][0], jobs[0][1] + 1)
        with self.assertRaisesRegex(ValueError, 'workload differs'):
            compare_traces(changed, results, record, 2)
        for key in ('trace_sha256', 'completed_in_shift'):
            corrupt = copy.deepcopy(record)
            corrupt['scenarios'][1][key] = '0' * 64 if key == 'trace_sha256' else -1
            with self.assertRaisesRegex(ValueError, 'schedule or metrics differ'):
                compare_traces(jobs, results, corrupt, 2)

    def test_invalid_physical_trace_is_rejected_even_if_its_hash_is_reanchored(self):
        jobs, original, record = self.inputs()
        for case in ('duplicate', 'bool_id', 'wrong_duration', 'overlap'):
            results, saved = copy.deepcopy(original), copy.deepcopy(record)
            trace = results['fcfs']['trace']
            if case == 'duplicate': trace[1] = copy.deepcopy(trace[0])
            elif case == 'bool_id': trace[0]['job_id'] = False
            elif case == 'wrong_duration': trace[0]['duration'] += 1
            else:
                trace[2]['technician'] = trace[1]['technician']
            saved['scenarios'][1]['trace_sha256'] = digest(trace)
            expected = {'duplicate': 'every workload job exactly once', 'bool_id': 'plain integer',
                        'wrong_duration': 'invalid job identity', 'overlap': 'intervals overlap'}[case]
            with self.subTest(case=case), self.assertRaisesRegex(ValueError, expected):
                compare_traces(jobs, results, saved, 2)

    def test_unsupported_selection_is_rejected(self):
        for seed, n in [(30, 2), (0, 4), (True, 2), (0, True)]:
            with self.assertRaises(ValueError): inspect(seed, n)

    def test_corrupted_saved_trace_cli_is_nonzero_with_no_success_output(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            for name in ('demo_policy_trace.py', 'policy_comparison.py', 'batch.py', 'simulate.py', 'policy_comparison_results.json'):
                shutil.copy2(ROOT / name, target / name)
            path = target / 'policy_comparison_results.json'
            saved = json.loads(path.read_text()); saved['runs'][0]['scenarios'][1]['trace_sha256'] = '0' * 64
            path.write_text(json.dumps(saved))
            result = subprocess.run([sys.executable, str(target / 'demo_policy_trace.py')], capture_output=True, text=True, timeout=15)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, '')
        self.assertIn('schedule or metrics differ', result.stderr)
