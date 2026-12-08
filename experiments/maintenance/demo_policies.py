"""Recompute all policy results, trace hashes and the independent historical FCFS baseline."""
import json
from pathlib import Path
from policy_comparison import run_policy_experiment

ROOT = Path(__file__).resolve().parent


def verify_report(actual, expected, baseline):
    if actual != expected:
        raise ValueError('Policy evaluation differs from policy_comparison_results.json')
    if actual['fcfs_baseline_runs'] != baseline['runs']:
        raise ValueError('FCFS baseline differs from batch_results.json')
    return {'checks_passed': True, 'synthetic': True,
            'scenario_count': sum(len(r['scenarios']) for r in actual['runs']),
            'fcfs_matches_batch': True,
            'two_technician_results': [r for r in actual['summary'] if r['technicians'] == 2],
            'two_technician_changes': [r for r in actual['paired_changes'] if r['technicians'] == 2]}


def main():
    try:
        result = verify_report(run_policy_experiment(),
                               json.loads((ROOT / 'policy_comparison_results.json').read_text(encoding='utf-8')),
                               json.loads((ROOT / 'batch_results.json').read_text(encoding='utf-8')))
    except (ValueError, OSError) as error:
        raise SystemExit(f'Policy walkthrough failed: {error}') from error
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
