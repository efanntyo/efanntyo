"""Regenerate full paired estimate-error evidence before presenting summaries."""
import json
from pathlib import Path
from estimate_errors import run_experiment

ROOT = Path(__file__).resolve().parent


def verify(actual, expected):
    if actual != expected:
        raise ValueError('estimate-error evidence differs')
    for row in actual['paired_changes']:
        if row['model']=='common_double' and any(
            v != {'mean':0.0,'bootstrap_percentile_95':[0.0,0.0]} for v in row['metrics'].values()):
            raise ValueError('common scaling changed dispatch ordering')
    return {'checks_passed':True,'synthetic':True,
            'scenario_count':sum(len(r['scenarios']) for r in actual['runs']),
            'two_technician_changes':[r for r in actual['paired_changes'] if r['technicians']==2]}


if __name__=='__main__':
    print(json.dumps(verify(run_experiment(),json.loads((ROOT/'estimate_error_results.json').read_text())),indent=2,allow_nan=False))
