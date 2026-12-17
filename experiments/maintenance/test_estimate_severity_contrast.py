import copy
import json
from pathlib import Path
from statistics import mean
import subprocess
import sys
import tempfile
import unittest
from batch import bootstrap_mean
from demo_estimate_severity_contrast import verify
from estimate_errors import METRICS
from estimate_replications import run_experiment
from estimate_severity_contrast import build_contrast

ROOT = Path(__file__).resolve().parent


class SeverityContrastTests(unittest.TestCase):
    def test_direct_pairing_and_workload_bootstrap_with_hand_calculated_values(self):
        source = run_experiment([0, 1, 2], (2,), 2, (.25, .5), 100)
        # Deliberately unequal within-workload spread exposes pooled-replicate inference.
        differences = [[0, 20], [2, 2], [-4, 4]]
        for row, diffs in zip(source['runs'], differences):
            for s in row['scenarios']:
                if s['amplitude'] in (.25, .5):
                    for m in METRICS:
                        s[m] = 10 if s['amplitude'] == .25 else 10 + diffs[s['replicate']]
        original = copy.deepcopy(source)
        result = build_contrast(source)
        for m in METRICS:
            self.assertEqual([r['paired_changes'][0]['metrics'][m] for r in result['runs']], [10, 2, 0])
            observed = result['summary'][0]['metrics'][m]
            self.assertEqual(observed, bootstrap_mean([10, 2, 0], 100))
            self.assertNotEqual(observed, bootstrap_mean([0, 20, 2, 2, -4, 4], 100))
        self.assertEqual(source, original)

    def test_real_simulation_uses_matched_replicates_and_rejects_broken_pairs(self):
        source = run_experiment([0, 1], (1, 2), 2, (.25, .5), 100)
        result = build_contrast(source)
        for row, out in zip(source['runs'], result['runs']):
            for pair in out['paired_changes']:
                for m in METRICS:
                    deltas = []
                    for r in range(2):
                        values = {s['amplitude']: s[m] for s in row['scenarios']
                                  if s['technicians'] == pair['technicians'] and s['replicate'] == r}
                        deltas.append(values[.5] - values[.25])
                    self.assertEqual(pair['metrics'][m], mean(deltas))
        for fault in ('missing', 'duplicate', 'work', 'nan', 'bool', 'replicate', 'seed'):
            bad = copy.deepcopy(source)
            selected = next(s for s in bad['runs'][0]['scenarios'] if s['amplitude'] == .5)
            if fault == 'missing': bad['runs'][0]['scenarios'].remove(selected)
            elif fault == 'duplicate': bad['runs'][0]['scenarios'].append(copy.deepcopy(selected))
            elif fault == 'work': selected['actual_repair_minutes'] += 1
            elif fault == 'nan': selected[METRICS[0]] = float('nan')
            elif fault == 'bool': selected[METRICS[0]] = True
            elif fault == 'replicate': selected['replicate'] = True
            else: bad['runs'].pop()
            with self.subTest(fault=fault), self.assertRaises(ValueError): build_contrast(bad)
        for low, high in ((.5, .25), (0, .5), (.25, .75), (True, .5)):
            with self.assertRaises(ValueError): build_contrast(source, low, high)

    def test_saved_evidence_rejects_value_and_type_corruption(self):
        saved = json.loads((ROOT / 'estimate_severity_contrast_results.json').read_text())
        self.assertTrue(verify(saved, saved)['checks_passed'])
        for key, value in (('schema_version', True), ('schema_version', 1.0), ('source_sha256', 'corrupt')):
            bad = copy.deepcopy(saved); bad[key] = value
            with self.assertRaisesRegex(ValueError, 'evidence'): verify(bad, saved)
        bad = copy.deepcopy(saved); bad['runs'][0]['paired_changes'][0]['metrics'][METRICS[0]] += 1
        with self.assertRaisesRegex(ValueError, 'evidence'): verify(bad, saved)

    def test_real_demo_from_other_directory_matches_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run([sys.executable, str(ROOT / 'demo_estimate_severity_contrast.py')],
                                    cwd=tmp, capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, '')
        self.assertEqual(result.stdout, (ROOT / 'estimate_severity_contrast_demo.json').read_text())


if __name__ == '__main__': unittest.main()
