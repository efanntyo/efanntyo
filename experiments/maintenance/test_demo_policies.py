import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from demo_policies import ROOT, verify_report


class PolicyWalkthroughTests(unittest.TestCase):
    def test_real_cli_from_another_directory_matches_saved_output(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run([sys.executable, str(ROOT / 'demo_policies.py')], cwd=directory,
                                    capture_output=True, text=True, timeout=45)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), json.loads((ROOT / 'policy_demo_results.json').read_text()))

    def test_trace_drift_rejected_despite_identical_metrics(self):
        expected = json.loads((ROOT / 'policy_comparison_results.json').read_text())
        baseline = json.loads((ROOT / 'batch_results.json').read_text())
        actual = copy.deepcopy(expected)
        actual['runs'][0]['scenarios'][0]['trace_sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'evaluation differs'):
            verify_report(actual, expected, baseline)

    def test_independent_fcfs_baseline_drift_rejected(self):
        expected = json.loads((ROOT / 'policy_comparison_results.json').read_text())
        baseline = json.loads((ROOT / 'batch_results.json').read_text())
        baseline['runs'][0]['scenarios'][0]['completed_in_shift'] += 1
        with self.assertRaisesRegex(ValueError, 'baseline differs'):
            verify_report(expected, expected, baseline)

    def test_corrupted_snapshot_cli_fails_without_printing_success(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            for name in ['demo_policies.py', 'policy_comparison.py', 'batch.py', 'simulate.py',
                         'policy_comparison_results.json', 'batch_results.json']:
                shutil.copy2(ROOT / name, target / name)
            path = target / 'policy_comparison_results.json'
            expected = json.loads(path.read_text())
            expected['runs'][0]['scenarios'][0]['completed_in_shift'] += 1
            path.write_text(json.dumps(expected))
            result = subprocess.run([sys.executable, str(target / 'demo_policies.py')],
                                    capture_output=True, text=True, timeout=45)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, '')
        self.assertIn('evaluation differs', result.stderr)
