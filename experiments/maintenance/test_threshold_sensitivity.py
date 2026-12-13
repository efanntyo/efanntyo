import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from aging_policy import POLICY, run_aging_experiment
from batch import bootstrap_mean
from demo_thresholds import ROOT, verify
from policy_comparison import METRICS
from threshold_sensitivity import run_threshold_experiment


class ThresholdSensitivityTests(unittest.TestCase):
    def test_zero_sixty_and_large_threshold_preserve_existing_controls(self):
        report = run_threshold_experiment([0, 1], [1, 2], 100, [0, 60, 1e6])
        baseline = run_aging_experiment([0, 1], [1, 2], 100)
        verify(report, report, baseline)
        for row, old in zip(report['runs'], baseline['runs']):
            for candidate in row['scenarios']:
                policy = {0: 'fcfs', 60: POLICY, 1e6: 'shortest_available'}[candidate['threshold_minutes']]
                control = next(s for s in old['scenarios'] if s['policy'] == policy
                               and s['technicians'] == candidate['technicians'])
                for key in METRICS:
                    self.assertEqual(candidate[key], control[key])
                # Selection-reason tags differ at extremes, so do not compare trace hashes there.
                if policy == POLICY:
                    self.assertEqual(candidate['trace_sha256'], control['trace_sha256'])

    def test_sorted_configuration_invalid_thresholds_and_existing_domain_checks(self):
        a = run_threshold_experiment([1, 0], [2, 1], 100, [120, 30, 60])
        self.assertEqual(a, run_threshold_experiment([0, 1], [1, 2], 100))
        for values in [[], [60], [30, 120], [60, 60], [True, 60], [-1, 60],
                       [float('nan'), 60], [float('inf'), 60], ['30', 60]]:
            with self.subTest(values=values), self.assertRaises(ValueError):
                run_threshold_experiment([0, 1], [1, 2], 100, values)
        for args in [([0],), ([0, 0],), ([True, 1],), ([0, 1], []), ([0, 1], [1, 2], 99)]:
            with self.assertRaises(ValueError): run_threshold_experiment(*args)

    def test_paired_seed_arithmetic_and_summary_denominators(self):
        report = run_threshold_experiment([0, 1, 2], [1, 2], 100)
        for change in report['paired_changes']:
            for metric in METRICS:
                deltas = []
                for row in report['runs']:
                    values = {s['threshold_minutes']: s[metric] for s in row['scenarios']
                              if s['technicians'] == change['technicians']}
                    deltas.append(values[change['threshold_minutes']] - values[60])
                self.assertEqual(change['metrics'][metric], bootstrap_mean(deltas, 100))
        for summary in report['summary']:
            for metric in METRICS:
                raw = [s[metric] for row in report['runs'] for s in row['scenarios']
                       if s['threshold_minutes'] == summary['threshold_minutes']
                       and s['technicians'] == summary['technicians']]
                self.assertEqual(len(raw), 3)
                self.assertEqual(summary['metrics'][metric], bootstrap_mean(raw, 100))

    def test_corrupt_report_baseline_or_sixty_control_is_rejected(self):
        report = run_threshold_experiment([0, 1], [1, 2], 100)
        baseline = run_aging_experiment([0, 1], [1, 2], 100)
        bad = copy.deepcopy(report); bad['runs'][0]['scenarios'][0]['trace_sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'threshold report differs'): verify(bad, report, baseline)
        bad = copy.deepcopy(baseline); bad['runs'][0]['seed'] = 99
        with self.assertRaisesRegex(ValueError, 'earlier aging baseline'): verify(report, report, bad)
        bad = copy.deepcopy(report)
        next(s for s in bad['runs'][0]['scenarios'] if s['threshold_minutes'] == 60)['aged_dispatches'] += 1
        with self.assertRaisesRegex(ValueError, '60-minute control'): verify(bad, bad, baseline)

    def test_real_walkthrough_is_portable_and_matches_full_saved_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            run = subprocess.run([sys.executable, str(ROOT / 'demo_thresholds.py')], cwd=directory,
                                 capture_output=True, text=True, timeout=90)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(run.stdout, (ROOT / 'threshold_demo_results.json').read_text())
        self.assertEqual(json.loads(run.stdout)['scenario_count'], 270)
