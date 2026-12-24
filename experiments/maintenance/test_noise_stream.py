import copy
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from estimate_replications import estimates_for, run_experiment
from policy_comparison import digest
from simulate import events

ROOT = Path(__file__).resolve().parent


class NoiseStreamTests(unittest.TestCase):
    def test_explicit_namespace_and_shared_signs_preserve_actual_work(self):
        jobs = events(0)
        original = copy.deepcopy(jobs)
        for stream in (None, 0, 1, 123456):
            key = 'maintenance-estimate-severity-v1:0:2'
            if stream is not None:
                key += f':stream:{stream}'
            rng = random.Random(key)
            signs = [rng.choice((-1, 1)) for _ in jobs]
            for amplitude in (0, .25, .5):
                actual = estimates_for(jobs, 0, 2, amplitude, noise_stream=stream)
                self.assertEqual(actual, [d * (1 + amplitude * sign)
                                         for (_, d), sign in zip(jobs, signs)])
        self.assertNotEqual(estimates_for(jobs, 0, 2, .5),
                            estimates_for(jobs, 0, 2, .5, noise_stream=0))
        self.assertNotEqual(estimates_for(jobs, 0, 2, .5, noise_stream=0),
                            estimates_for(jobs, 0, 2, .5, noise_stream=1))
        self.assertEqual(jobs, original)

    def test_reports_retain_controls_pairing_and_workload_inference(self):
        baseline = run_experiment([0, 1, 2], (1, 2), 2, (.25, .5), 100)
        for stream in (0, 1):
            report = run_experiment([2, 0, 1], (2, 1), 2, (.5, .25), 100, noise_stream=stream)
            self.assertEqual(report, run_experiment([0, 1, 2], (1, 2), 2, (.25, .5), 100, noise_stream=stream))
            self.assertEqual(report['configuration']['noise_stream'], stream)
            self.assertEqual(len(report['summary']), 4)
            self.assertTrue(all(row['workload_count'] == 3 for row in report['summary']))
            for row, old in zip(report['runs'], baseline['runs']):
                self.assertEqual(row['workload_sha256'], old['workload_sha256'])
                self.assertEqual(row['scenarios'][:2], old['scenarios'][:2])
                for case in row['scenarios'][2:]:
                    expected = estimates_for(events(row['seed']), row['seed'], case['replicate'],
                                             case['amplitude'], noise_stream=stream)
                    self.assertEqual(case['estimates_sha256'], digest(expected))
                    self.assertEqual(case['actual_repair_minutes'], row['scenarios'][0]['actual_repair_minutes'])
        self.assertNotIn('noise_stream', baseline['configuration'])

    def test_invalid_stream_rejects_before_workload_generation(self):
        for stream in (True, False, -1, 1.5, '0', float('nan'), float('inf'), [], {}):
            with self.subTest(stream=stream), patch('estimate_replications.events') as generate:
                with self.assertRaisesRegex(ValueError, 'noise_stream'):
                    run_experiment(noise_stream=stream)
                generate.assert_not_called()
                with self.assertRaisesRegex(ValueError, 'noise_stream'):
                    estimates_for([], 0, 0, .5, noise_stream=stream)

    def test_real_portable_cli_reports_selected_stream_and_rejects_without_json(self):
        with tempfile.TemporaryDirectory() as directory:
            sentinel = Path(directory) / 'keep.txt'
            sentinel.write_text('caller retained')
            command = [sys.executable, str(ROOT / 'estimate_replications.py')]
            selected = subprocess.run(command + ['--noise-stream', '0'], cwd=directory,
                                      capture_output=True, text=True, timeout=60)
            self.assertEqual(selected.returncode, 0, selected.stderr)
            self.assertEqual(selected.stderr, '')
            self.assertEqual(json.loads(selected.stdout), run_experiment(noise_stream=0))
            for value in ('-1', 'true', '1.5'):
                bad = subprocess.run(command + ['--noise-stream', value], cwd=directory,
                                     capture_output=True, text=True, timeout=10)
                self.assertEqual(bad.returncode, 2)
                self.assertEqual(bad.stdout, '')
                self.assertIn('error:', bad.stderr)
            self.assertEqual(sentinel.read_text(), 'caller retained')
            self.assertEqual(sorted(p.name for p in Path(directory).iterdir()), ['keep.txt'])


if __name__ == '__main__':
    unittest.main()
