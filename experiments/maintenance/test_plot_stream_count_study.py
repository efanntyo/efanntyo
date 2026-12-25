import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent


@unittest.skipUnless(importlib.util.find_spec('matplotlib'), 'optional Matplotlib required')
class StreamCountChartTests(unittest.TestCase):
    def test_all_points_and_intervals_are_verified_rows(self):
        from plot_stream_count_study import chart_data, METRICS
        report = json.loads((ROOT / 'stream_count_study_results.json').read_text())
        rows = chart_data()
        self.assertEqual([r['label'] for r in rows], ['Stream 0', 'Stream 1', 'Stream 2', 'Stream 3', 'Mean of streams 0–3'])
        for actual, source in zip(rows, report['per_stream']):
            self.assertEqual(actual['metrics'], source['paired_count_contrast']['metrics'])
        self.assertEqual(rows[-1]['metrics'], report['selected_stream_mean_count_change'])
        self.assertEqual(len(rows) * len(METRICS), 15)
        self.assertEqual(rows[-1]['metrics']['mean_wait_minutes_all_arrivals'],
                         {'mean': .034, 'bootstrap_percentile_95': [-.0128, .0826]})

    def test_actual_portable_svg_and_caller_preservation(self):
        with tempfile.TemporaryDirectory() as directory:
            sentinel = Path(directory) / 'keep.txt'
            sentinel.write_text('caller retained')
            run = subprocess.run([sys.executable, str(ROOT / 'plot_stream_count_study.py'), '--check'],
                                 cwd=directory, capture_output=True, text=True, timeout=90)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn('SVG matches committed bytes', run.stdout)
            self.assertEqual(run.stderr, '')
            self.assertEqual(sentinel.read_text(), 'caller retained')
            self.assertEqual(list(Path(directory).iterdir()), [sentinel])
        labels = ' '.join(ET.fromstring((ROOT / 'stream_count_study.svg').read_bytes()).itertext())
        for text in ('Stream 0', 'Stream 3', 'Mean of streams 0–3', 'same 30 workloads',
                     'pointwise 95%', 'Different panel scales', 'not 120 independent rows',
                     'Descriptive ranges are in the table', '+0.0340'):
            self.assertIn(text, labels)

    def test_unplotted_record_history_and_svg_corruption_refuse_success(self):
        for target in ('stream_count_study_results.json', 'estimate_replication_results.json', 'stream_count_study.svg'):
            with self.subTest(target=target), tempfile.TemporaryDirectory() as directory:
                lab = Path(directory) / 'lab'
                shutil.copytree(ROOT, lab, ignore=shutil.ignore_patterns('__pycache__'))
                path = lab / target
                if target == 'stream_count_study_results.json':
                    report = json.loads(path.read_text())
                    report['workloads'][-1]['stream_count_changes'][-1]['metrics']['max_wait_minutes'] += .01
                    path.write_text(json.dumps(report))
                elif target.endswith('.json'):
                    report = json.loads(path.read_text())
                    report['runs'][-1]['scenarios'][-1]['trace_sha256'] = 'changed'
                    path.write_text(json.dumps(report))
                else:
                    path.write_bytes(path.read_bytes() + b'\n<!-- changed -->\n')
                evidence = path.read_bytes()
                svg = (lab / 'stream_count_study.svg').read_bytes()
                run = subprocess.run([sys.executable, str(lab / 'plot_stream_count_study.py'), '--check'],
                                     cwd=directory, capture_output=True, text=True, timeout=90)
                self.assertEqual(run.returncode, 1, run.stderr)
                self.assertEqual(run.stdout, '')
                self.assertIn('Stream/count chart failed', run.stderr)
                self.assertEqual(path.read_bytes(), evidence)
                self.assertEqual((lab / 'stream_count_study.svg').read_bytes(), svg)


if __name__ == '__main__':
    unittest.main()
