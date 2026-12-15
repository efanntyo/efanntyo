import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent


@unittest.skipUnless(importlib.util.find_spec('matplotlib'), 'optional Matplotlib required')
class EstimateErrorChartTests(unittest.TestCase):
    def test_selected_values_and_intervals_are_exact_verified_report_rows(self):
        from plot_estimate_errors import chart_data
        report = json.loads((ROOT / 'estimate_error_results.json').read_text())
        self.assertEqual(chart_data(), [r for r in report['paired_changes'] if r['technicians'] == 2])
        rows = chart_data()
        self.assertEqual([r['model'] for r in rows], ['common_double', 'binary_noise'])
        self.assertEqual(rows[0]['metrics']['max_wait_minutes']['bootstrap_percentile_95'], [0.0, 0.0])
        self.assertEqual(rows[1]['metrics']['max_wait_minutes']['bootstrap_percentile_95'], [-2.7939, 1.5156])

    def test_real_portable_check_and_svg_context(self):
        with tempfile.TemporaryDirectory() as directory:
            run = subprocess.run([sys.executable, str(ROOT / 'plot_estimate_errors.py'), '--check'],
                                 cwd=directory, capture_output=True, text=True, timeout=90)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn('SVG matches committed bytes', run.stdout)
        import xml.etree.ElementTree as ET
        labels = ' '.join(ET.fromstring((ROOT / 'estimate_error_comparison.svg').read_bytes()).itertext())
        for value in ['Common scale: 2 x actual', 'Binary noise: 0.5 / 1.5 x', 'same 30 paired workloads',
                      'Panels use different scales', 'pointwise 95%', 'Change versus perfect estimates', 'one noise draw per job']:
            self.assertIn(value, labels)

    def test_changed_evidence_or_svg_fails_without_rewriting_or_success(self):
        for target in ['estimate_error_results.json', 'estimate_error_comparison.svg']:
            with self.subTest(target=target), tempfile.TemporaryDirectory() as directory:
                lab = Path(directory) / 'lab'
                shutil.copytree(ROOT, lab, ignore=shutil.ignore_patterns('__pycache__'))
                path = lab / target
                if target.endswith('.json'):
                    report = json.loads(path.read_text())
                    report['runs'][0]['scenarios'][0]['trace_sha256'] = 'synthetic changed trace'
                    path.write_text(json.dumps(report))
                else:
                    path.write_bytes(path.read_bytes() + b'\n<!-- synthetic corruption -->\n')
                before = (lab / 'estimate_error_comparison.svg').read_bytes()
                run = subprocess.run([sys.executable, str(lab / 'plot_estimate_errors.py'), '--check'],
                                     cwd=directory, capture_output=True, text=True, timeout=90)
                self.assertNotEqual(run.returncode, 0)
                self.assertEqual(run.stdout, '')
                self.assertIn('Estimate-error chart failed', run.stderr)
                self.assertEqual((lab / 'estimate_error_comparison.svg').read_bytes(), before)
