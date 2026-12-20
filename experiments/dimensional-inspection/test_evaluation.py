"""Controls for real evaluation, historical evidence and deliberately wrong runtimes."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import evaluate

ROOT = Path(__file__).resolve().parent


class EvaluationTests(unittest.TestCase):
    def run_cli(self, source, cwd, *args):
        return subprocess.run([sys.executable, str(source / 'evaluate.py'), *args], cwd=cwd,
                              capture_output=True, text=True, timeout=30)

    def copy_lab(self, target):
        for name in ('inspect.cpp', 'evaluate.py', 'evaluation-output.json'):
            shutil.copy2(ROOT / name, target / name)

    def test_complete_check_is_portable_and_preserves_caller(self):
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            marker = directory / 'case.pgm'
            marker.write_text('caller-owned')
            run = self.run_cli(ROOT, directory, '--check')
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(run.stdout, (ROOT / 'evaluation-output.json').read_text())
            self.assertEqual(marker.read_text(), 'caller-owned')
            self.assertEqual([p.name for p in directory.iterdir()], ['case.pgm'])
            report = json.loads(run.stdout)
            self.assertEqual(report['checked_process_cases'], 459)
            self.assertEqual(report['expected_exit_counts'], {'0': 216, '1': 216, '2': 27})
            self.assertEqual(report['max_absolute_dimension_error_mm'], 0)

    def test_full_trace_is_observable_and_complete(self):
        with tempfile.TemporaryDirectory() as directory:
            run = self.run_cli(ROOT, directory, '--trace')
            self.assertEqual(run.returncode, 0, run.stderr)
            records = json.loads(run.stdout)
            self.assertEqual(len(records), 459)
            self.assertEqual(len({r['id'] for r in records}), 459)
            for row in records:
                self.assertEqual(row['expected_exit'], row['observed_exit'])
                self.assertEqual(len(row['input_sha256']), 64)
                if row['expected_report'] is None:
                    self.assertIsNone(row['observed_report'])
                else:
                    evaluate.check_measurement(row['observed_report'], row['expected_report'])

    def test_damaged_and_type_coerced_saved_evidence_fails_without_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            self.copy_lab(directory)
            path = directory / 'evaluation-output.json'
            original = path.read_text()
            for replacement in [original.replace('"checked_process_cases": 459', '"checked_process_cases": 458'),
                                original.replace('"protocol_version": 1', '"protocol_version": true')]:
                with self.subTest(replacement=replacement[:30]):
                    path.write_text(replacement)
                    run = self.run_cli(directory, directory, '--check')
                    self.assertNotEqual(run.returncode, 0)
                    self.assertEqual(run.stdout, '')
                    self.assertEqual(path.read_text(), replacement)
                    self.assertIn('saved evaluation differs', run.stderr)

    def test_actual_runtime_mutants_are_detected_without_success_output(self):
        changes = [
            ('const int x_pixels = right-left+1', 'const int x_pixels = right-left'),
            ('return pass ? 0 : 1;', 'return 0;'),
            ('if (count != (right-left+1)*(bottom-top+1))',
             'if (false && count != (right-left+1)*(bottom-top+1))'),
        ]
        for before, after in changes:
            with self.subTest(before=before), tempfile.TemporaryDirectory() as directory:
                directory = Path(directory)
                self.copy_lab(directory)
                path = directory / 'inspect.cpp'
                source = path.read_text()
                self.assertEqual(source.count(before), 1)
                path.write_text(source.replace(before, after))
                evidence = (directory / 'evaluation-output.json').read_bytes()
                run = self.run_cli(directory, directory, '--check')
                self.assertNotEqual(run.returncode, 0)
                self.assertEqual(run.stdout, '')
                self.assertIn('ValueError', run.stderr)
                self.assertEqual((directory / 'evaluation-output.json').read_bytes(), evidence)

    def test_report_types_wrong_values_and_extra_fields_are_rejected(self):
        expected = dict(x_pixels=1, y_pixels=1, x_mm=0.5, y_mm=0.5, within_tolerance=True)
        for key, value in [('x_pixels', True), ('x_mm', False), ('x_mm', float('nan')),
                           ('within_tolerance', 1), ('y_mm', 0.75), ('extra', 0)]:
            actual = copy.deepcopy(expected)
            actual[key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                evaluate.check_measurement(actual, expected)
        evaluate.check_measurement(expected, expected)


if __name__ == '__main__':
    unittest.main()
