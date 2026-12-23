"""Independent arithmetic, source-drift and real portable evidence checks."""
import copy
import json
from pathlib import Path
from statistics import mean
import subprocess
import sys
import tempfile
import shutil
import unittest
from unittest.mock import patch
from batch import bootstrap_mean
from estimate_errors import METRICS
from estimate_replications import run_experiment
from estimate_draw_sensitivity import ROOT,build_sensitivity,run_sensitivity


class DrawSensitivityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources=[run_experiment([0,1,2],(2,),k,(.5,),100) for k in (2,3)]

    def test_paired_contrast_uses_workload_means_and_nested_real_sources(self):
        before=copy.deepcopy(self.sources);report=build_sensitivity(self.sources)
        self.assertEqual(report,build_sensitivity(list(reversed(self.sources))))
        self.assertEqual(self.sources,before)
        self.assertEqual(report['total_scheduled_scenarios'],21)
        self.assertEqual(report['configuration']['replicate_counts'],[2,3])
        contrast=report['paired_count_contrasts'][0];self.assertEqual(contrast['workload_count'],3)
        for metric in METRICS:
            deltas=[]
            for small,large in zip(*[s['runs'] for s in self.sources]):
                baseline=next(c for c in small['scenarios'] if c['amplitude']==0)
                groups=[]
                for row in (small,large):
                    noisy=[c[metric]-baseline[metric] for c in row['scenarios'] if c['amplitude']==.5]
                    groups.append(mean(noisy))
                deltas.append(groups[1]-groups[0])
            self.assertEqual(contrast['metrics'][metric],bootstrap_mean(deltas,100,20261130))
        self.assertEqual(json.loads(json.dumps(report,allow_nan=False)),report)
        report['configuration']['seeds'].append(999)
        self.assertEqual(self.sources,before)

    def test_missing_duplicate_changed_prefix_or_arithmetic_is_rejected(self):
        variants=[]
        bad=copy.deepcopy(self.sources);bad[0]['runs'][0]['scenarios'][-1]['trace_sha256']='changed';variants.append(bad)
        bad=copy.deepcopy(self.sources);bad[1]['runs'][0]['workload_sha256']='changed';variants.append(bad)
        bad=copy.deepcopy(self.sources);bad[0]['runs'][0]['scenarios'].append(copy.deepcopy(bad[0]['runs'][0]['scenarios'][0]));variants.append(bad)
        bad=copy.deepcopy(self.sources);bad[1]['runs'][0]['scenarios'].pop();variants.append(bad)
        bad=copy.deepcopy(self.sources);bad[0]['runs'].pop();variants.append(bad)
        bad=copy.deepcopy(self.sources);bad[0]['configuration']['threshold_minutes']=61;variants.append(bad)
        bad=copy.deepcopy(self.sources);bad[0]['summary'][0]['metrics'][METRICS[0]]['mean']+=1;variants.append(bad)
        bad=copy.deepcopy(self.sources);bad[0]['runs'][0]['replicate_mean_paired_changes'][0]['metrics'][METRICS[0]]+=1;variants.append(bad)
        for i,bad in enumerate(variants):
            with self.subTest(case=i),self.assertRaises(ValueError):build_sensitivity(bad)
        with self.assertRaises(ValueError):build_sensitivity([self.sources[0],self.sources[0]])

    def test_bad_draw_counts_fail_before_scheduling(self):
        for counts in ([],[5],[2,2],[True,3],[1,2],[2,3.0],[-1,2]):
            with self.subTest(counts=counts),patch('estimate_draw_sensitivity.run_experiment') as runner:
                with self.assertRaises(ValueError):run_sensitivity(counts)
                runner.assert_not_called()

    def test_real_portable_check_preserves_caller_and_refuses_changed_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);copyroot=root/'maintenance'
            shutil.copytree(ROOT,copyroot,ignore=shutil.ignore_patterns('__pycache__'))
            marker=root/'keep.txt';marker.write_text('caller bytes')
            path=copyroot/'estimate_draw_sensitivity_results.json';original=path.read_bytes()
            old=copyroot/'estimate_replication_results.json';old_bytes=old.read_bytes()
            cmd=[sys.executable,str(copyroot/'estimate_draw_sensitivity.py'),'--check']
            result=subprocess.run(cmd,cwd=root,capture_output=True,text=True,timeout=90)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(result.stdout,'Verified 6570 scheduled scenarios, nested draw prefixes and 30 workload inference units; saved evidence unchanged.\n')
            path.write_text('{}\n');result=subprocess.run(cmd,cwd=root,capture_output=True,text=True,timeout=90)
            self.assertNotEqual(result.returncode,0);self.assertEqual(result.stdout,'');self.assertIn('saved draw-sensitivity evidence differs',result.stderr)
            self.assertEqual(path.read_text(),'{}\n');path.write_bytes(original)
            old.write_text('{}\n');result=subprocess.run(cmd,cwd=root,capture_output=True,text=True,timeout=90)
            self.assertNotEqual(result.returncode,0);self.assertEqual(result.stdout,'');self.assertIn('historical five-draw evidence differs',result.stderr)
            self.assertEqual(old.read_text(),'{}\n');self.assertEqual(marker.read_text(),'caller bytes')
            self.assertEqual(path.read_bytes(),original)
