from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
from plot_policy_trace import chart_data, ROOT
from demo_policy_trace import inspect


class PolicyChartDataTests(unittest.TestCase):
    def test_bars_preserve_every_job_and_exact_service_geometry(self):
        data, verified = chart_data(), inspect()
        self.assertEqual((data['seed'], data['technicians'], data['highlight_job']), (0, 2, 16))
        for panel in data['panels']:
            self.assertEqual(len(panel['bars']), 40)
            for bar, row in zip(panel['bars'], verified['raw_traces'][panel['policy']]):
                self.assertEqual((bar['job_id'], bar['start'], bar['width'], bar['end']),
                                 (row['job_id'], row['start'], row['duration'], row['end']))
                self.assertAlmostEqual(bar['start'] + bar['width'], bar['end'])
                self.assertEqual(bar['long_job'], row['duration'] > 25)
            self.assertEqual(sum(b['highlight'] for b in panel['bars']), 1)
            self.assertLess(max(b['end'] for b in panel['bars']), data['x_limit'])
        self.assertEqual(data['horizon'], 480)
        self.assertEqual([round(next(b['wait'] for b in p['bars'] if b['highlight']), 6) for p in data['panels']],
                         [31.658423, 291.499570])

    def test_saved_trace_validation_failure_is_not_suppressed(self):
        with patch('plot_policy_trace.inspect', side_effect=ValueError('saved trace mismatch')):
            with self.assertRaisesRegex(ValueError, 'saved trace mismatch'):
                chart_data()


class OptionalPolicyRenderingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            import matplotlib
        except ImportError:
            raise unittest.SkipTest('optional Matplotlib not installed; chart job runs these tests')

    def test_svg_matches_saved_bytes_and_discloses_labels_limits(self):
        from plot_policy_trace import render, TARGET
        actual = render(chart_data())
        self.assertEqual(actual, TARGET.read_bytes())
        tree = ET.fromstring(actual)
        text = ' '.join(tree.itertext())
        for label in ('31.66 min', '291.50 min', 'Exact durations assumed known', '480-minute shift end'):
            self.assertIn(label, text)
        self.assertNotIn('<dc:date>', actual.decode())

    def test_real_check_cli_is_portable_and_rejects_corrupted_chart(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run([sys.executable, str(ROOT / 'plot_policy_trace.py'), '--check'],
                                    cwd=directory, capture_output=True, text=True, timeout=20)
            self.assertEqual(result.returncode, 0, result.stderr)
            target = Path(directory)
            for name in ('plot_policy_trace.py', 'demo_policy_trace.py', 'policy_comparison.py', 'simulate.py', 'batch.py', 'policy_comparison_results.json'):
                shutil.copy2(ROOT / name, target / name)
            (target / 'policy_trace_comparison.svg').write_text('<svg>corrupt synthetic fixture</svg>')
            bad = subprocess.run([sys.executable, str(target / 'plot_policy_trace.py'), '--check'],
                                 cwd=directory, capture_output=True, text=True, timeout=20)
            self.assertNotEqual(bad.returncode, 0)
            self.assertEqual(bad.stdout, '')
            self.assertIn('differs from committed chart', bad.stderr)
