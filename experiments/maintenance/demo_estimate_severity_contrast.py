"""Recompute the full 990-scenario source before checking direct severity contrasts."""
import json
from pathlib import Path
from demo_estimate_replications import verify as verify_source
from estimate_replications import run_experiment
from estimate_severity_contrast import build_contrast
from policy_comparison import digest

ROOT = Path(__file__).resolve().parent


def verify(actual, expected):
    # Canonical JSON distinguishes bool/int/float values as well as keys and rows.
    if digest(actual) != digest(expected):
        raise ValueError('direct severity contrast evidence differs')
    return {'checks_passed': True, 'synthetic': True,
            'source_sha256': actual['source_sha256'],
            'workload_count': len(actual['runs']), 'source_scenario_count': actual['source_scenario_count'],
            'two_technician_high_minus_low': next(
                r for r in actual['summary'] if r['technicians'] == 2)}


def main():
    source = run_experiment()
    verify_source(source, json.loads((ROOT / 'estimate_replication_results.json').read_text()),
                  json.loads((ROOT / 'estimate_error_results.json').read_text()))
    result = verify(build_contrast(source), json.loads(
        (ROOT / 'estimate_severity_contrast_results.json').read_text()))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
