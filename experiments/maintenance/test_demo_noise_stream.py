import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent


class NoiseStreamWalkthroughTests(unittest.TestCase):
    def invoke(self, root, caller):
        return subprocess.run([sys.executable, str(root / 'demo_noise_stream.py')], cwd=caller,
                              capture_output=True, text=True, timeout=60)

    def test_portable_full_output_and_caller_preservation(self):
        with tempfile.TemporaryDirectory() as directory:
            caller = Path(directory)
            sentinel = caller / 'keep.json'
            sentinel.write_text('{"caller":"retained"}')
            result = self.invoke(ROOT, caller)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, '')
            self.assertEqual(result.stdout, (ROOT / 'noise_stream_demo_results.json').read_text())
            self.assertEqual(sentinel.read_text(), '{"caller":"retained"}')
            self.assertEqual(list(caller.iterdir()), [sentinel])

    def test_changed_or_type_coerced_saved_evidence_fails_without_rewriting(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / 'lab'
            shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns('__pycache__'))
            path = root / 'noise_stream_demo_results.json'
            original = json.loads(path.read_text())
            for value in ('corrupt', False):
                bad = json.loads(json.dumps(original))
                if value is False:
                    bad['reports'][1]['stream'] = False
                else:
                    bad['reports'][2]['full_report_sha256'] = value
                text = json.dumps(bad)
                path.write_text(text)
                result = self.invoke(root, Path(directory))
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(result.stdout, '')
                self.assertIn('evidence differs', result.stderr)
                self.assertEqual(path.read_text(), text)

    def test_ignored_selector_and_late_unplotted_record_cannot_print_success(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / 'lab'
            shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns('__pycache__'))
            source = root / 'estimate_replications.py'
            original = source.read_text()
            mutations = [
                ('report = run_experiment(noise_stream=args.noise_stream)',
                 'report = run_experiment()'),
                ('return report', "if noise_stream == 1:\n        report['runs'][-1]['scenarios'][-1]['trace_sha256'] = 'corrupt'\n    return report")
            ]
            for before, after in mutations:
                self.assertEqual(original.count(before), 1)
                source.write_text(original.replace(before, after))
                result = self.invoke(root, Path(directory))
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(result.stdout, '')
                self.assertIn('walkthrough failed', result.stderr)
                self.assertEqual(source.read_text(), original.replace(before, after))


if __name__ == '__main__':
    unittest.main()
