"""Verify repair-duration results and the independent uniform baseline."""
import json
from pathlib import Path
from service_variability import run_service_experiment

ROOT = Path(__file__).resolve().parent


def verify_report(actual, expected, baseline):
    if actual != expected:
        raise ValueError('Repair-duration evaluation differs from service_variability_results.json')
    summary = [{k: v for k, v in row.items() if k != 'model'}
               for row in actual['summary'] if row['model'] == 'uniform']
    runs = [{'seed': row['seed'], 'scenarios': row['scenarios']}
            for row in actual['runs'] if row['model'] == 'uniform']
    if summary != baseline['summary'] or runs != baseline['runs']:
        raise ValueError('Uniform baseline differs from batch_results.json')
    return {'checks_passed': True, 'synthetic': True,
            'scenario_count': sum(len(row['scenarios']) for row in actual['runs']),
            'uniform_matches_batch': True,
            'service_totals': actual['service_totals'],
            'two_technician_results': [row for row in actual['summary'] if row['technicians'] == 2],
            'two_technician_model_changes': [row for row in actual['paired_changes']
                                              if row['technicians'] == 2]}


def main():
    try:
        report = verify_report(run_service_experiment(),
                               json.loads((ROOT / 'service_variability_results.json').read_text(encoding='utf-8')),
                               json.loads((ROOT / 'batch_results.json').read_text(encoding='utf-8')))
    except (ValueError, OSError) as error:
        raise SystemExit(f'Repair-duration walkthrough failed: {error}') from error
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
