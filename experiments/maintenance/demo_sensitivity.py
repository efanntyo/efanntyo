"""Recompute and verify the workload evaluation, then print a compact walkthrough."""
import json
from pathlib import Path
from sensitivity import run_sensitivity

ROOT = Path(__file__).resolve().parent


def verify_report(actual, expected, baseline):
    if actual != expected:
        raise ValueError('Workload evaluation differs from sensitivity_results.json')
    count = actual['configuration']['baseline_job_count']
    summary = [{k: v for k, v in row.items() if k != 'job_count'}
               for row in actual['summary'] if row['job_count'] == count]
    runs = [{k: v for k, v in row.items() if k != 'job_count'}
            for row in actual['runs'] if row['job_count'] == count]
    if summary != baseline['summary'] or runs != baseline['runs']:
        raise ValueError('40-job baseline differs from batch_results.json')
    return {'checks_passed': True, 'synthetic': True,
            'scenario_count': sum(len(row['scenarios']) for row in actual['runs']),
            'baseline_jobs': count, 'baseline_matches_batch': True,
            'two_technician_results': [row for row in actual['summary'] if row['technicians'] == 2],
            'two_technician_load_changes': [row for row in actual['paired_changes']
                                             if row['technicians'] == 2]}


def main():
    try:
        report = verify_report(run_sensitivity(),
                               json.loads((ROOT / 'sensitivity_results.json').read_text()),
                               json.loads((ROOT / 'batch_results.json').read_text()))
    except (ValueError, OSError) as error:
        raise SystemExit(f'Sensitivity walkthrough failed: {error}') from error
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
