"""Regenerate the full severity sweep and check its historical perfect controls."""
import json
from pathlib import Path
from estimate_replications import run_experiment
from estimate_errors import METRICS

ROOT=Path(__file__).resolve().parent


def verify(actual, expected, baseline):
    if actual!=expected:raise ValueError('replicated estimate evidence differs')
    for row in actual['runs']:
        old=next(r for r in baseline['runs'] if r['seed']==row['seed'])
        if row['workload_sha256']!=old['workload_sha256']:raise ValueError('historical workload changed')
        for s in row['scenarios']:
            if s['amplitude']!=0:continue
            control=next(c for c in old['scenarios'] if c['model']=='perfect' and c['technicians']==s['technicians'])
            for key in (*METRICS,'trace_sha256','estimates_sha256','actual_repair_minutes'):
                if s[key]!=control[key]:raise ValueError('historical perfect control changed')
    return {'checks_passed':True,'synthetic':True,'workload_count':len(actual['runs']),
            'scenario_count':sum(len(r['scenarios']) for r in actual['runs']),
            'historical_perfect_controls_preserved':True,
            'two_technician_changes':[r for r in actual['summary'] if r['technicians']==2]}


if __name__=='__main__':
    print(json.dumps(verify(run_experiment(),json.loads((ROOT/'estimate_replication_results.json').read_text()),
                           json.loads((ROOT/'estimate_error_results.json').read_text())),indent=2,allow_nan=False))
