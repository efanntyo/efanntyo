"""Recompute aging results and preserve the complete earlier policy baseline."""
import json
from pathlib import Path
from aging_policy import run_aging_experiment
from policy_comparison import digest

ROOT = Path(__file__).resolve().parent


def verify(actual, expected, baseline):
    if actual != expected:
        raise ValueError('aging report differs from saved evidence')
    if actual['baseline_report_sha256'] != digest(baseline):
        raise ValueError('earlier policy baseline differs')
    for new, old in zip(actual['runs'], baseline['runs'], strict=True):
        if new['seed'] != old['seed'] or new['workload_sha256'] != old['workload_sha256'] or new['scenarios'][:6] != old['scenarios']:
            raise ValueError('workload or original policy scenarios changed')
    return {'checks_passed': True, 'synthetic': True, 'scenario_count': sum(len(r['scenarios']) for r in actual['runs']),
            'original_policy_report_preserved': True, 'aging_threshold_minutes': 60,
            'two_technician_changes': [r for r in actual['paired_changes'] if r['technicians'] == 2]}


def main():
    try:
        result = verify(run_aging_experiment(), json.loads((ROOT / 'aging_results.json').read_text()),
                        json.loads((ROOT / 'policy_comparison_results.json').read_text()))
    except (ValueError, OSError) as error:
        raise SystemExit(f'Aging walkthrough failed: {error}') from error
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
