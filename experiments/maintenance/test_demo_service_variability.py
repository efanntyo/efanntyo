import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from demo_service_variability import ROOT, verify_report


class ServiceWalkthroughTests(unittest.TestCase):
    def test_real_cli_from_another_directory_matches_walkthrough(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run([sys.executable, str(ROOT / 'demo_service_variability.py')],
                                    cwd=directory, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout),
                         json.loads((ROOT / 'service_variability_demo_results.json').read_text()))

    def test_rejects_a_changed_scenario_even_with_unchanged_aggregate(self):
        expected = json.loads((ROOT / 'service_variability_results.json').read_text())
        baseline = json.loads((ROOT / 'batch_results.json').read_text())
        actual = copy.deepcopy(expected)
        actual['runs'][0]['scenarios'][0]['completed_in_shift'] += 1
        with self.assertRaisesRegex(ValueError, 'evaluation differs'):
            verify_report(actual, expected, baseline)

    def test_rejects_independent_baseline_drift(self):
        expected = json.loads((ROOT / 'service_variability_results.json').read_text())
        baseline = json.loads((ROOT / 'batch_results.json').read_text())
        baseline['runs'][0]['scenarios'][0]['completed_in_shift'] += 1
        with self.assertRaisesRegex(ValueError, 'baseline differs'):
            verify_report(expected, expected, baseline)

    def test_cli_failure_is_nonzero_and_does_not_print_success(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            for name in ['demo_service_variability.py', 'service_variability.py', 'batch.py', 'simulate.py',
                         'service_variability_results.json', 'batch_results.json']:
                shutil.copy2(ROOT / name, target / name)
            path = target / 'service_variability_results.json'
            report = json.loads(path.read_text())
            report['runs'][0]['scenarios'][0]['completed_in_shift'] += 1
            path.write_text(json.dumps(report))
            result = subprocess.run([sys.executable, str(target / 'demo_service_variability.py')],
                                    capture_output=True, text=True, timeout=30)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, '')
        self.assertIn('evaluation differs', result.stderr)


if __name__ == '__main__':
    unittest.main()
