import copy
import json
from pathlib import Path
import shutil
from statistics import mean
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from batch import bootstrap_mean
from estimate_errors import METRICS
from stream_count_study import build_study, run_study

ROOT = Path(__file__).resolve().parent


class StreamCountStudyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report, cls.sources = run_study((0, 1), (2, 3), (0, 1, 2), 100)

    def test_manual_pairing_and_workload_denominators(self):
        r = self.report
        before = copy.deepcopy(self.sources)
        self.assertEqual(r['total_scheduled_scenarios'], 42)
        self.assertEqual(r['distinct_scheduled_configurations'], 21)
        self.assertEqual(r['workload_inference_units'], 3)
        for metric in METRICS:
            per_workload = []
            stream_means = []
            all_deltas = []
            for group in self.sources:
                deltas = []
                for low, high in zip(group[0]['runs'], group[1]['runs']):
                    def effect(row):
                        control = row['scenarios'][0][metric]
                        return mean(s[metric] - control for s in row['scenarios'] if s['amplitude'] != 0)
                    deltas.append(effect(high) - effect(low))
                # Range is defined on the four-decimal reported stream means.
                stream_means.append(round(mean(deltas), 4))
                all_deltas.append(deltas)
            per_workload = [mean(values) for values in zip(*all_deltas)]
            self.assertEqual(r['selected_stream_mean_count_change'][metric], bootstrap_mean(per_workload, 100))
            self.assertEqual(r['descriptive_range_of_stream_means'][metric], [min(stream_means), max(stream_means)])
        self.assertEqual(self.sources, before)

    def test_source_drift_and_duplicate_namespaces_are_rejected(self):
        bad = copy.deepcopy(self.sources)
        bad[1][1]['runs'][0]['scenarios'][1]['trace_sha256'] = 'changed'
        with self.assertRaises(ValueError):
            build_study(bad)
        with self.assertRaisesRegex(ValueError, 'distinct explicit'):
            build_study([self.sources[0], self.sources[0]])
        bad = copy.deepcopy(self.sources)
        for source in bad[1]:
            source['configuration']['noise_stream'] = True
        with self.assertRaises(ValueError):
            build_study(bad)
        bad = copy.deepcopy(self.sources)
        for source in bad[1]:
            for row in source['runs']:
                row['workload_sha256'] = 'different'
        with self.assertRaisesRegex(ValueError, 'workload or perfect-control'):
            build_study(bad)

    def test_invalid_grid_fails_before_experiments(self):
        for kwargs in ({'streams': [0]}, {'streams': [False, 1]}, {'streams': [0, 0]},
                       {'streams': [-1, 1]}, {'counts': [2]}, {'counts': [2, 2]},
                       {'counts': [True, 3]}, {'counts': [2, 3, 4]}):
            with self.subTest(kwargs=kwargs), patch('stream_count_study.run_experiment') as run:
                with self.assertRaises(ValueError):
                    run_study(**kwargs)
                run.assert_not_called()

    def test_portable_real_check_and_saved_record_corruption_refusal(self):
        with tempfile.TemporaryDirectory() as directory:
            caller = Path(directory)
            sentinel = caller / 'keep.txt'
            sentinel.write_text('retained')
            command = [sys.executable, str(ROOT / 'stream_count_study.py'), '--check']
            result = subprocess.run(command, cwd=caller, capture_output=True, text=True, timeout=90)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('3240 study scenarios', result.stdout)
            self.assertEqual(result.stderr, '')
            lab = caller / 'lab'
            shutil.copytree(ROOT, lab, ignore=shutil.ignore_patterns('__pycache__'))
            path = lab / 'stream_count_study_results.json'
            bad = json.loads(path.read_text())
            bad['workloads'][-1]['stream_count_changes'][-1]['metrics'][METRICS[0]] += .01
            text = json.dumps(bad)
            path.write_text(text)
            result = subprocess.run([sys.executable, str(lab / 'stream_count_study.py'), '--check'],
                                    cwd=caller, capture_output=True, text=True, timeout=90)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stdout, '')
            self.assertIn('saved stream/count evidence differs', result.stderr)
            self.assertEqual(path.read_text(), text)
            self.assertEqual(sentinel.read_text(), 'retained')


if __name__ == '__main__':
    unittest.main()
