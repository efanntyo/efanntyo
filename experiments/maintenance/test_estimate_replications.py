import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from statistics import mean
from batch import bootstrap_mean
from demo_estimate_replications import verify
from estimate_errors import METRICS
from estimate_replications import estimates_for, run_experiment
from simulate import events

ROOT=Path(__file__).resolve().parent


class ReplicationTests(unittest.TestCase):
    def test_error_streams_are_reproducible_shared_across_severity_and_do_not_change_work(self):
        jobs=events(0);original=copy.deepcopy(jobs)
        self.assertEqual(estimates_for(jobs,0,0,0),[d for _,d in jobs])
        low=estimates_for(jobs,0,0,.25);high=estimates_for(jobs,0,0,.5)
        self.assertEqual(high,estimates_for(jobs,0,0,.5))
        self.assertNotEqual(high,estimates_for(jobs,0,1,.5))
        for a,b,(_,d) in zip(low,high,jobs):
            self.assertIn(a,(d*.75,d*1.25));self.assertIn(b,(d*.5,d*1.5))
            self.assertAlmostEqual((a/d-1)/.25,(b/d-1)/.5)
        self.assertEqual(jobs,original)

    def test_summary_bootstraps_workload_means_not_pooled_replicates(self):
        r=run_experiment([2,0,1],(2,),3,(.5,),100)
        self.assertEqual(r,run_experiment([0,1,2],(2,),3,(.5,),100))
        self.assertEqual(sum(len(x['scenarios']) for x in r['runs']),12)
        self.assertEqual(r['summary'][0]['workload_count'],3)
        for metric in METRICS:
            means=[]
            for row in r['runs']:
                base=next(s for s in row['scenarios'] if s['amplitude']==0)
                noisy=[s for s in row['scenarios'] if s['amplitude']==.5]
                delta=mean(s[metric]-base[metric] for s in noisy)
                self.assertEqual(row['replicate_mean_paired_changes'][0]['metrics'][metric],delta)
                self.assertTrue(all(s['actual_repair_minutes']==base['actual_repair_minutes'] for s in noisy))
                means.append(delta)
            self.assertEqual(r['summary'][0]['metrics'][metric],bootstrap_mean(means,100))

    def test_full_saved_evidence_and_historical_controls_reject_corruption(self):
        r=json.loads((ROOT/'estimate_replication_results.json').read_text())
        base=json.loads((ROOT/'estimate_error_results.json').read_text())
        self.assertTrue(verify(r,r,base)['historical_perfect_controls_preserved'])
        bad=copy.deepcopy(r);bad['runs'][0]['scenarios'][-1]['trace_sha256']='corrupt'
        with self.assertRaisesRegex(ValueError,'evidence'):verify(bad,r,base)
        bad=copy.deepcopy(base);bad['runs'][0]['scenarios'][0]['trace_sha256']='corrupt'
        with self.assertRaisesRegex(ValueError,'control'):verify(r,r,bad)

    def test_invalid_settings_fail_before_evaluation(self):
        for kwargs in ({'seeds':[0]},{'seeds':[False,1]},{'seeds':[0,0]},
                       {'technicians':[]},{'technicians':[True]},{'technicians':[1,1]},
                       {'replicates':1},{'replicates':True},{'amplitudes':[]},
                       {'amplitudes':[0]},{'amplitudes':[.5,.5]},{'amplitudes':[float('nan')]},
                       {'amplitudes':[True]},{'resamples':99}):
            with self.subTest(kwargs=kwargs),self.assertRaises(ValueError):run_experiment(**kwargs)
        for amplitude in (-1,1,True,float('nan'),float('inf')):
            with self.assertRaises(ValueError):estimates_for(events(0),0,0,amplitude)

    def test_real_demo_from_other_directory_matches_full_summary_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            r=subprocess.run([sys.executable,str(ROOT/'demo_estimate_replications.py')],cwd=tmp,capture_output=True,text=True,timeout=60)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(r.stderr,'')
        self.assertEqual(r.stdout,(ROOT/'estimate_replication_demo.json').read_text())


if __name__=='__main__':unittest.main()
