import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent


class StatisticsWalkthroughTests(unittest.TestCase):
    def run_demo(self, script, cwd):
        return subprocess.run([sys.executable, str(script)], cwd=cwd,
                              capture_output=True, text=True, timeout=30)

    def copy_demo(self, destination):
        for name in ('demo_statistics.py', 'batch.py', 'simulate.py', 'batch_results.json'):
            shutil.copyfile(ROOT / name, destination / name)
        return destination / 'demo_statistics.py'

    def test_portable_complete_output_and_caller_files_preserved(self):
        evidence = (ROOT / 'batch_results.json').read_bytes()
        with tempfile.TemporaryDirectory() as tmp:
            cwd = Path(tmp)
            (cwd / 'keep.txt').write_text('caller data')
            result = self.run_demo(ROOT / 'demo_statistics.py', cwd)
            self.assertEqual((cwd / 'keep.txt').read_text(), 'caller data')
            self.assertEqual(sorted(x.name for x in cwd.iterdir()), ['keep.txt'])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, '')
        self.assertEqual(result.stdout, (ROOT / 'statistics_demo_results.json').read_text())
        report = json.loads(result.stdout)
        self.assertEqual(report['rejected_case_count'], 18)
        self.assertEqual(report['historical_control']['scenarios'], 90)
        self.assertEqual((ROOT / 'batch_results.json').read_bytes(), evidence)

    def test_corrupt_or_type_coerced_historical_evidence_fails_without_rewrite(self):
        for mutation in ('value', 'type'):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as tmp:
                directory = Path(tmp)
                script = self.copy_demo(directory)
                path = directory / 'batch_results.json'
                evidence = json.loads(path.read_text())
                if mutation == 'value':
                    evidence['runs'][0]['scenarios'][0]['arrivals'] = 41
                else:
                    evidence['schema_version'] = True
                path.write_text(json.dumps(evidence))
                before = path.read_bytes()
                result = self.run_demo(script, directory)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, '')
                self.assertIn('historical batch evidence differs', result.stderr)
                self.assertEqual(path.read_bytes(), before)

    def test_invalid_acceptance_or_overflow_regression_cannot_report_success(self):
        for mutation, expected in (('accept_nan', 'invalid input accepted'),
                                   ('overflow', 'finite endpoint/quartile control differs')):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as tmp:
                directory = Path(tmp)
                script = self.copy_demo(directory)
                path = directory / 'batch.py'
                source = path.read_text()
                if mutation == 'accept_nan':
                    source = source.replace('    values = list(values)\n',
                        '    values = list(values)\n    if any(type(v) is float and math.isnan(v) for v in values): return 0\n', 1)
                else:
                    source = source.replace('    if a < 0 < b:', '    if False:', 1)
                path.write_text(source)
                result = self.run_demo(script, directory)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, '')
                self.assertIn(expected, result.stderr)
                self.assertNotIn('checks_passed', result.stderr)


if __name__ == '__main__':
    unittest.main()
