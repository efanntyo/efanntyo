import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from estimate_errors import METRICS
from workload_influence import analyze

ROOT = Path(__file__).resolve().parent


class WorkloadInfluenceTests(unittest.TestCase):
    def fixture(self):
        return {'configuration': {'seeds': [7, 3, 9], 'streams': [0, 1]}, 'workload_inference_units': 3,
                'workloads': [{'seed': s, 'stream_count_changes': [
                    {'stream': stream, 'metrics': {m: value + delta for m in METRICS}}
                    for stream, delta in [(0, -1), (1, 1)]],
                    'mean_across_selected_streams': {m: value for m in METRICS}}
                    for s, value in [(7, 0), (3, 3), (9, 9)]]}

    def test_hand_calculated_omissions_keep_workload_units_and_inputs(self):
        source = self.fixture(); before = copy.deepcopy(source)
        result = analyze(source)
        for metric in METRICS:
            row = result['metrics'][metric]
            self.assertEqual(row['full_workload_mean'], 4)
            self.assertEqual(row['leave_one_out_mean_range'], [1.5, 6])
            self.assertEqual(row['most_influential_seed'], 9)
            self.assertEqual(row['largest_absolute_mean_change'], 2.5)
            self.assertEqual([r['mean'] for r in row['omissions']], [6, 4.5, 1.5])
            self.assertEqual([r['remaining_workloads'] for r in row['omissions']], [2]*3)
        self.assertEqual(source, before)
        result['selected_streams'].append(999);self.assertEqual(source, before)

    def test_invalid_identities_pairing_nonfinite_and_aggregate_drift(self):
        source = self.fixture()
        mutations = [lambda r: r['configuration'].update(seeds=[7, 7, 9]),
                     lambda r: r.update(workload_inference_units=6),
                     lambda r: r['workloads'].reverse(),
                     lambda r: r['workloads'][0]['stream_count_changes'].reverse(),
                     lambda r: r['workloads'][0]['mean_across_selected_streams'].update({METRICS[0]: 123})]
        for mutation in mutations:
            bad = copy.deepcopy(source);mutation(bad)
            with self.assertRaises(ValueError):analyze(bad)
        for value in [True, '1', float('nan'), float('inf')]:
            bad = copy.deepcopy(source)
            bad['workloads'][0]['stream_count_changes'][0]['metrics'][METRICS[0]] = value
            with self.assertRaises(ValueError):analyze(bad)

    def test_actual_portable_cli_checks_complete_evidence_and_refuses_corruption(self):
        with tempfile.TemporaryDirectory() as directory:
            caller = Path(directory);sentinel = caller/'keep.txt';sentinel.write_text('retained')
            run = subprocess.run([sys.executable, str(ROOT/'workload_influence.py'), '--check'], cwd=caller,
                                 text=True, capture_output=True, timeout=90)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn('30 leave-one-workload omissions', run.stdout)
            lab = caller/'lab';shutil.copytree(ROOT, lab, ignore=shutil.ignore_patterns('__pycache__'))
            for name in ['workload_influence_results.json', 'stream_count_study_results.json']:
                path = lab/name;original = path.read_text();bad = json.loads(original)
                if name.startswith('workload'):
                    bad['metrics'][METRICS[0]]['omissions'][-1]['mean'] += 1
                else:bad['workloads'][-1]['stream_count_changes'][-1]['metrics'][METRICS[0]] += 1
                text = json.dumps(bad);path.write_text(text)
                run = subprocess.run([sys.executable, str(lab/'workload_influence.py'), '--check'], cwd=caller,
                                     text=True, capture_output=True, timeout=90)
                self.assertEqual(run.returncode, 1);self.assertEqual(run.stdout, '')
                self.assertIn('evidence differs', run.stderr);self.assertEqual(path.read_text(), text)
                path.write_text(original)
            self.assertEqual(sentinel.read_text(), 'retained')


if __name__ == '__main__':
    unittest.main()
