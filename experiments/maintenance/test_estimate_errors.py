import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from aging_policy import schedule_aging
from demo_estimate_errors import verify
from estimate_errors import estimates_for, run_experiment, METRICS, MODELS
from simulate import events

ROOT=Path(__file__).resolve().parent


class EstimateErrorTests(unittest.TestCase):
    def test_models_preserve_jobs_and_common_scale_order_and_actual_work(self):
        for seed in range(3):
            jobs=events(seed);original=copy.deepcopy(jobs)
            for n in (1,2,3):
                control=schedule_aging(jobs,n)
                for model in MODELS:
                    est=estimates_for(jobs,seed,model)
                    self.assertEqual(len(est),len(jobs))
                    result=schedule_aging(jobs,n,estimates=est)
                    if model!='binary_noise':
                        self.assertEqual([r['job_id'] for r in result['trace']], [r['job_id'] for r in control['trace']])
                        self.assertEqual(result['metrics'],control['metrics'])
                    self.assertEqual(sum(r['duration'] for r in result['trace']),sum(d for _,d in jobs))
                    for row in result['trace']:
                        self.assertEqual(row['duration'],jobs[row['job_id']][1])
                        self.assertEqual(row['end'],row['start']+row['duration'])
            self.assertEqual(jobs,original)
            noisy=estimates_for(jobs,seed,'binary_noise')
            self.assertTrue(all(e in (d*.5,d*1.5) for e,(_,d) in zip(noisy,jobs)))

    def test_pairing_reproducibility_and_hand_computed_mean_delta(self):
        result=run_experiment([1,0],(2,1),100)
        self.assertEqual(result,run_experiment([0,1],(1,2),100))
        for row in result['paired_changes']:
            for m in METRICS:
                values=[]
                for run in result['runs']:
                    case=next(s for s in run['scenarios'] if s['model']==row['model'] and s['technicians']==row['technicians'])
                    base=next(s for s in run['scenarios'] if s['model']=='perfect' and s['technicians']==row['technicians'])
                    values.append(case[m]-base[m])
                self.assertEqual(row['metrics'][m]['mean'],round(sum(values)/len(values),4))
                if row['model']=='common_double':self.assertEqual(values,[0,0])

    def test_invalid_configuration_rejected(self):
        for kwargs in ({'seeds':[0]}, {'seeds':[0,0]}, {'seeds':[False,1]},
                       {'technicians':[True]}, {'technicians':[]}, {'technicians':[1,1]},
                       {'resamples':True}, {'resamples':99}):
            with self.subTest(kwargs=kwargs),self.assertRaises(ValueError):run_experiment(**kwargs)
        with self.assertRaises(ValueError):estimates_for(events(0),0,'unknown')

    def test_corrupted_seed_evidence_or_summary_rejected(self):
        report=run_experiment([0,1],(1,),100)
        for location in ('seed','summary','trace'):
            bad=copy.deepcopy(report)
            if location=='seed':bad['runs'][0]['seed']=999
            elif location=='trace':bad['runs'][0]['scenarios'][0]['trace_sha256']='wrong'
            else:bad['paired_changes'][0]['metrics'][METRICS[0]]['mean']=999
            with self.subTest(location=location),self.assertRaises(ValueError):verify(bad,report)

    def test_portable_demo_recomputes_complete_saved_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            run=subprocess.run([sys.executable,str(ROOT/'demo_estimate_errors.py')],cwd=directory,
                               text=True,capture_output=True,timeout=60)
            self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(run.stdout,(ROOT/'estimate_error_demo.json').read_text())


if __name__=='__main__':unittest.main()
