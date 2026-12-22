"""Real process and false-success controls for the original finite calibration study."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from calibration import ROOT, generate, study


class CalibrationTests(unittest.TestCase):
    def test_complete_real_cli_study_and_interval_classes(self):
        report=generate()
        self.assertEqual(report,json.loads((ROOT/'calibration-output.json').read_text()))
        self.assertEqual([r['ideal_interval_classification'] for r in report['cases']],
                         ['all_pass','sensitive','sensitive','all_fail'])
        self.assertEqual([r['samples'][1]['exit'] for r in report['cases']],[0,0,1,1])
        self.assertEqual(report['cli_cases'],12)

    def test_portable_cli_preserves_caller_and_rejects_changed_saved_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);copy=root/'candidate';shutil.copytree(ROOT,copy)
            marker=root/'keep.txt';marker.write_text('caller bytes')
            before=(copy/'rectangle.pgm').read_bytes()
            cmd=[sys.executable,str(copy/'calibration.py'),'--check']
            result=subprocess.run(cmd,cwd=root,capture_output=True,text=True,timeout=30)
            self.assertEqual((result.returncode,result.stdout),(0,''),result.stderr)
            evidence=copy/'calibration-output.json';evidence.write_text('{}\n')
            result=subprocess.run(cmd,cwd=root,capture_output=True,text=True,timeout=30)
            self.assertNotEqual(result.returncode,0);self.assertEqual(result.stdout,'')
            self.assertIn('saved calibration evidence differs',result.stderr)
            self.assertEqual(evidence.read_text(),'{}\n')
            self.assertEqual(marker.read_text(),'caller bytes')
            self.assertEqual((copy/'rectangle.pgm').read_bytes(),before)

    def test_real_always_pass_mutant_is_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);source=(ROOT/'inspect.cpp').read_text()
            self.assertEqual(source.count('const bool pass ='),1)
            path=root/'mutant.cpp';path.write_text(source.replace('const bool pass =','const bool actual =').replace('std::abs(y_mm-expected_y) <= tolerance;', 'std::abs(y_mm-expected_y) <= tolerance;\n        const bool pass = actual || !actual;'))
            binary=root/'inspect'
            subprocess.run(['g++','-std=c++17','-Wall','-Wextra','-Werror','-pedantic','-O2',str(path),'-o',str(binary)],check=True,timeout=30)
            with self.assertRaisesRegex(RuntimeError,'CLI decision'):
                study(binary)
