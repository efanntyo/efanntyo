"""Real evidence regeneration, chart geometry and copied-runtime failure controls."""
import subprocess
import shutil
import sys
import tempfile
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET
from render_calibration import ROOT,render


class CalibrationVisualTests(unittest.TestCase):
    def test_all_observed_points_and_ideal_interval_geometry(self):
        svg=render();self.assertEqual(svg,(ROOT/'calibration.svg').read_text())
        root=ET.fromstring(svg);ns={'s':'http://www.w3.org/2000/svg'}
        points=root.findall('.//s:circle',ns);self.assertEqual(len(points),12)
        exits=[[0,0,0],[1,0,1],[1,1,0],[1,1,1]]
        names=['robust_pass','nominal_pass_sensitive','nominal_fail_sensitive','robust_fail']
        for i,point in enumerate(points):
            row,col=divmod(i,3);a=point.attrib
            self.assertEqual(a['data-case'],names[row]);self.assertEqual(a['data-pitch'],['3/8','1/2','5/8'][col])
            self.assertEqual(a['data-exit'],str(exits[row][col]));self.assertEqual(a['cx'],['140','440','740'][col])
            self.assertEqual(a['cy'],str(159+row*125));self.assertEqual(a['fill'],'#1e8449' if exits[row][col]==0 else '#b03a2e')
        bands=[p for p in root.findall('.//s:line',ns) if 'data-ideal' in p.attrib]
        self.assertEqual([(p.attrib['data-ideal'],p.attrib['x1'],p.attrib['x2']) for p in bands],
            [('robust_pass','140','740'),('nominal_pass_sensitive','290','590'),('nominal_fail_sensitive','740','740')])
        self.assertIn('not measured uncertainty',svg)

    def test_portable_check_refuses_changed_evidence_and_svg_without_replacement(self):
        with tempfile.TemporaryDirectory() as directory:
            parent=Path(directory);copy=parent/'candidate'
            shutil.copytree(ROOT,copy,ignore=shutil.ignore_patterns('__pycache__'))
            marker=parent/'keep.txt';marker.write_text('caller bytes')
            evidence=copy/'calibration-output.json';old=evidence.read_text();chart=copy/'calibration.svg';oldsvg=chart.read_text()
            cmd=[sys.executable,str(copy/'render_calibration.py'),'--check']
            run=subprocess.run(cmd,cwd=parent,text=True,capture_output=True,timeout=30)
            self.assertEqual(run.returncode,0,run.stderr);self.assertEqual(run.stdout,'Verified 12 CLI cases and four ideal-model interval panels; saved SVG unchanged.\n')
            evidence.write_text(old.replace('"within_tolerance": true','"within_tolerance": 1',1))
            broken=evidence.read_text();run=subprocess.run(cmd,cwd=parent,text=True,capture_output=True,timeout=30)
            self.assertNotEqual(run.returncode,0);self.assertEqual(run.stdout,'');self.assertIn('calibration evidence differs',run.stderr)
            self.assertEqual(evidence.read_text(),broken);self.assertEqual(chart.read_text(),oldsvg)
            evidence.write_text(old);chart.write_text(oldsvg.replace('#1e8449','#000000',1));broken=chart.read_text()
            run=subprocess.run(cmd,cwd=parent,text=True,capture_output=True,timeout=30)
            self.assertNotEqual(run.returncode,0);self.assertEqual(run.stdout,'');self.assertIn('saved calibration SVG differs',run.stderr)
            self.assertEqual(chart.read_text(),broken);self.assertEqual(marker.read_text(),'caller bytes')

    def test_changed_cli_decision_cannot_render_false_success(self):
        with tempfile.TemporaryDirectory() as directory:
            copy=Path(directory)/'candidate';shutil.copytree(ROOT,copy,ignore=shutil.ignore_patterns('__pycache__'))
            path=copy/'inspect.cpp';source=path.read_text();self.assertEqual(source.count('const bool pass ='),1)
            path.write_text(source.replace('const bool pass =','const bool actual =').replace(
                'std::abs(y_mm-expected_y) <= tolerance;',
                'std::abs(y_mm-expected_y) <= tolerance;\n        const bool pass = actual || !actual;'))
            before=(copy/'calibration.svg').read_bytes()
            run=subprocess.run([sys.executable,str(copy/'render_calibration.py'),'--check'],text=True,capture_output=True,timeout=30)
            self.assertNotEqual(run.returncode,0);self.assertEqual(run.stdout,'');self.assertIn('CLI decision',run.stderr)
            self.assertEqual((copy/'calibration.svg').read_bytes(),before)
