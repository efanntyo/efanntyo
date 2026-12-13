"""Recompute the threshold sweep and preserve the complete earlier aging report."""
import json
from pathlib import Path
from aging_policy import POLICY
from policy_comparison import METRICS, digest
from threshold_sensitivity import run_threshold_experiment

ROOT = Path(__file__).resolve().parent


def verify(actual, expected, baseline):
    if actual != expected:
        raise ValueError('threshold report differs from saved evidence')
    if actual['aging_baseline_sha256'] != digest(baseline):
        raise ValueError('earlier aging baseline differs')
    for new, old in zip(actual['runs'], baseline['runs'], strict=True):
        if new['seed'] != old['seed'] or new['workload_sha256'] != old['workload_sha256']:
            raise ValueError('paired workload changed')
        for row in old['scenarios']:
            if row['policy'] != POLICY:
                continue
            found = next(s for s in new['scenarios'] if s['threshold_minutes'] == 60
                         and s['technicians'] == row['technicians'])
            if any(found[k] != row[k] for k in (*METRICS, 'aged_dispatches', 'trace_sha256')):
                raise ValueError('60-minute control changed')
    return {'checks_passed': True, 'synthetic': True, 'aging_baseline_preserved': True,
            'scenario_count': sum(len(r['scenarios']) for r in actual['runs']),
            'two_technician_changes': [r for r in actual['paired_changes'] if r['technicians'] == 2]}


if __name__ == '__main__':
    try:
        result = verify(run_threshold_experiment(), json.loads((ROOT / 'threshold_results.json').read_text()),
                        json.loads((ROOT / 'aging_results.json').read_text()))
    except (ValueError, OSError) as error:
        raise SystemExit(f'Threshold walkthrough failed: {error}') from error
    print(json.dumps(result, indent=2, allow_nan=False))
