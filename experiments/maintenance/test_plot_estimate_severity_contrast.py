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
class SeverityContrastChartTests(unittest.TestCase):
    def test_selected_values_and_intervals_are_exact_verified_report_rows(self):
        from plot_estimate_severity_contrast import chart_data
        report = json.loads((ROOT / 'estimate_severity_contrast_results.json').read_text())
        self.assertEqual(chart_data(), report['summary'])
        rows = chart_data()
        self.assertEqual([r['technicians'] for r in rows], [1, 2, 3])
        self.assertEqual(rows[0]['metrics']['max_wait_minutes']['bootstrap_percentile_95'], [0.0, 0.0])
        self.assertEqual(rows[1]['metrics']['max_wait_minutes']['bootstrap_percentile_95'], [-0.3351, 1.2256])

    def test_real_portable_check_and_svg_context(self):
        with tempfile.TemporaryDirectory() as directory:
            run = subprocess.run([sys.executable, str(ROOT / 'plot_estimate_severity_contrast.py'), '--check'],
                                 cwd=directory, capture_output=True, text=True, timeout=90)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn('SVG matches committed bytes', run.stdout)
        import xml.etree.ElementTree as ET
        labels = ' '.join(ET.fromstring((ROOT / 'estimate_severity_contrast.svg').read_bytes()).itertext())
        for value in ['1 technician', '2 technicians', '3 technicians', 'Same 30 workloads',
                      'Panels use different scales', 'pointwise 95%', '±50% minus ±25%',
                      'five fixed error draws', 'Not individual-job bounds', '+0.8801']:
            self.assertIn(value, labels)

    def test_changed_evidence_or_svg_fails_without_rewriting_or_success(self):
        for target in ['estimate_replication_results.json', 'estimate_severity_contrast_results.json', 'estimate_severity_contrast.svg']:
            with self.subTest(target=target), tempfile.TemporaryDirectory() as directory:
                lab = Path(directory) / 'lab'
                shutil.copytree(ROOT, lab, ignore=shutil.ignore_patterns('__pycache__'))
                path = lab / target
                if target.endswith('.json'):
                    report = json.loads(path.read_text())
                    if 'scenarios' in report['runs'][0]:
                        report['runs'][0]['scenarios'][0]['trace_sha256'] = 'synthetic changed trace'
                    else:
                        report['runs'][0]['paired_changes'][0]['metrics']['max_wait_minutes'] += 1
                    path.write_text(json.dumps(report))
                else:
                    path.write_bytes(path.read_bytes() + b'\n<!-- synthetic corruption -->\n')
                before = (lab / 'estimate_severity_contrast.svg').read_bytes()
                run = subprocess.run([sys.executable, str(lab / 'plot_estimate_severity_contrast.py'), '--check'],
                                     cwd=directory, capture_output=True, text=True, timeout=90)
                self.assertNotEqual(run.returncode, 0)
                self.assertEqual(run.stdout, '')
                self.assertIn('Severity-contrast chart failed', run.stderr)
                self.assertEqual((lab / 'estimate_severity_contrast.svg').read_bytes(), before)
