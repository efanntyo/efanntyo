import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parent


@unittest.skipUnless(importlib.util.find_spec('matplotlib'),'optional Matplotlib required')
class DrawSensitivityChartTests(unittest.TestCase):
    def test_all_selected_points_and_intervals_are_verified_report_rows(self):
        from plot_estimate_draw_sensitivity import chart_data
        rows=chart_data();saved=json.loads((ROOT/'estimate_draw_sensitivity_results.json').read_text())
        self.assertEqual(rows,saved['paired_count_contrasts'])
        self.assertEqual(len(rows),12)
        self.assertEqual({(r['comparison_replicates'],r['amplitude'],r['technicians']) for r in rows},
                         {(k,a,n) for k in (10,20) for a in (.25,.5) for n in (1,2,3)})
        row=next(r for r in rows if r['comparison_replicates']==20 and r['amplitude']==.5 and r['technicians']==2)
        self.assertEqual(row['metrics']['mean_wait_minutes_all_arrivals'],
                         {'mean':.0611,'bootstrap_percentile_95':[-.0708,.1908]})
        self.assertTrue(all(r['workload_count']==30 for r in rows))

    def test_actual_portable_check_and_svg_context_preserve_caller(self):
        with tempfile.TemporaryDirectory() as directory:
            marker=Path(directory)/'keep.txt';marker.write_text('caller bytes')
            run=subprocess.run([sys.executable,str(ROOT/'plot_estimate_draw_sensitivity.py'),'--check'],
                               cwd=directory,text=True,capture_output=True,timeout=120)
            self.assertEqual(run.returncode,0,run.stderr);self.assertIn('SVG matches committed bytes',run.stdout)
            self.assertEqual(marker.read_text(),'caller bytes');self.assertEqual([p.name for p in Path(directory).iterdir()],['keep.txt'])
        labels=' '.join(ET.fromstring((ROOT/'estimate_draw_sensitivity.svg').read_bytes()).itertext())
        for value in ('1 technician','2 technicians','3 technicians','Mean wait: all arrivals','Maximum wait',
                      'Mean wait: repairs over 25 min','10−5 draws','20−5 draws','±25%','±50%','+0.0611',
                      'same 30 workloads','pointwise 95%','Panel scales differ','3,690 distinct configurations',
                      'only 30 inference units','Rows are correlated','Not convergence','All reported zero'):
            self.assertIn(value,labels)

    def test_unplotted_evidence_history_or_svg_drift_cannot_overwrite_or_report_success(self):
        for target in ('estimate_draw_sensitivity_results.json','estimate_replication_results.json','estimate_draw_sensitivity.svg'):
            with self.subTest(target=target),tempfile.TemporaryDirectory() as directory:
                lab=Path(directory)/'lab';shutil.copytree(ROOT,lab,ignore=shutil.ignore_patterns('__pycache__'))
                path=lab/target
                if target=='estimate_draw_sensitivity_results.json':
                    report=json.loads(path.read_text());report['runs'][-1]['count_means'][-1]['paired_changes'][-1]['metrics']['max_wait_minutes']+=1
                    path.write_text(json.dumps(report))
                elif target=='estimate_replication_results.json':
                    report=json.loads(path.read_text());report['runs'][-1]['scenarios'][-1]['trace_sha256']='changed historical record'
                    path.write_text(json.dumps(report))
                else:path.write_bytes(path.read_bytes()+b'\n<!-- changed chart -->\n')
                chart=lab/'estimate_draw_sensitivity.svg';before=chart.read_bytes();bad=path.read_bytes()
                run=subprocess.run([sys.executable,str(lab/'plot_estimate_draw_sensitivity.py'),'--check'],
                                   cwd=directory,text=True,capture_output=True,timeout=120)
                self.assertNotEqual(run.returncode,0);self.assertEqual(run.stdout,'');self.assertIn('Draw-sensitivity chart failed',run.stderr)
                self.assertEqual(chart.read_bytes(),before);self.assertEqual(path.read_bytes(),bad)
