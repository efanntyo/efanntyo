"""Real trace-to-raster geometry and portable corruption controls for the SVG demo."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

import evaluate
import render_demo

ROOT = Path(__file__).resolve().parent
NS = {'s': 'http://www.w3.org/2000/svg'}


class VisualTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        run = subprocess.run([sys.executable, str(ROOT/'evaluate.py'), '--trace'],
                             capture_output=True, text=True, timeout=30, check=True)
        cls.records = json.loads(run.stdout)

    def cli(self, source, cwd):
        return subprocess.run([sys.executable, str(source/'render_demo.py'), '--check'],
                              cwd=cwd, capture_output=True, text=True, timeout=30)

    def test_all_six_rasters_preserve_every_cell_and_visible_outcome(self):
        rendered = render_demo.figure(self.records)
        self.assertEqual(rendered, (ROOT/'inspection_demo.svg').read_text())
        svg = ET.fromstring(rendered)
        self.assertEqual(svg.get('viewBox'), '0 0 760 1000')
        self.assertIn('six verified CLI outcomes', svg.find('s:title', NS).text)
        cases = {c['id']: c for c in [*evaluate.rectangles(), *evaluate.rejections()]}
        for index, (identity, _) in enumerate(render_demo.SAMPLES, 1):
            panel = svg.find(f".//s:g[@id='sample-{index}']", NS)
            self.assertEqual(panel.get('data-case'), identity)
            raster = panel.find(f"s:g[@id='raster-{index}']", NS)
            cells = raster.findall('s:rect', NS)
            self.assertEqual(len(cells), 224)
            foreground = set()
            for cell in cells:
                x, y = map(int, cell.get('data-cell').split(','))
                self.assertEqual(cell.get('width'), '10')
                self.assertEqual(cell.get('height'), '10')
                self.assertEqual(float(cell.get('x')), 24+((index-1) % 2)*370+14+10*x)
                self.assertEqual(float(cell.get('y')), 110+((index-1)//2)*280+58+10*y)
                if cell.get('data-value') == '1':
                    foreground.add((x, y))
                    self.assertEqual(cell.get('fill'), '#176b9b')
                else:
                    self.assertEqual(cell.get('fill'), '#edf3f7')
            self.assertEqual(foreground, cases[identity]['points'])
            labels = ' '.join(panel.itertext())
            self.assertIn(f"exit {cases[identity]['exit']}", labels)
            if cases[identity]['expected'] is None:
                self.assertIn('No dimensions', labels)
            else:
                self.assertIn('2 x 1.5 mm', labels)
        self.assertIn('no camera, subpixel or factory accuracy claim', ' '.join(svg.itertext()))

    def test_real_check_is_portable_and_preserves_caller_files(self):
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            marker = directory/'inspection_demo.svg'
            marker.write_text('caller-owned')
            run = self.cli(ROOT, directory)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(run.stdout, 'Verified 459 CLI cases and all six raster panels; saved SVG unchanged.\n')
            self.assertEqual(marker.read_text(), 'caller-owned')
            self.assertEqual([p.name for p in directory.iterdir()], ['inspection_demo.svg'])

    def test_corrupt_svg_or_evaluation_fails_without_replacing_either(self):
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            for name in ('render_demo.py', 'evaluate.py', 'inspect.cpp', 'inspection_demo.svg', 'evaluation-output.json'):
                shutil.copy2(ROOT/name, directory/name)
            for damaged in ('inspection_demo.svg', 'evaluation-output.json'):
                with self.subTest(damaged=damaged):
                    for name in ('inspection_demo.svg', 'evaluation-output.json'):
                        shutil.copy2(ROOT/name, directory/name)
                    path = directory/damaged
                    path.write_text(path.read_text()+'damaged')
                    before = {name:(directory/name).read_bytes() for name in ('inspection_demo.svg', 'evaluation-output.json')}
                    run = self.cli(directory, directory)
                    self.assertNotEqual(run.returncode, 0)
                    self.assertEqual(run.stdout, '')
                    self.assertIn('ValueError', run.stderr)
                    self.assertEqual(before, {name:(directory/name).read_bytes() for name in before})

    def test_wrong_hash_exit_arguments_or_measurement_do_not_render(self):
        identity = render_demo.SAMPLES[0][0]
        for key, value in [('input_sha256', 'wrong'), ('observed_exit', True),
                           ('args', ['wrong']), ('observed_report', None)]:
            with self.subTest(key=key):
                rows = copy.deepcopy(self.records)
                row = next(r for r in rows if r['id'] == identity)
                row[key] = value
                with self.assertRaises(ValueError):
                    render_demo.figure(rows)
        with self.assertRaises(ValueError):
            render_demo.figure(self.records[:-1])


if __name__ == '__main__':
    unittest.main()
