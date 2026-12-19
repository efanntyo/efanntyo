"""Portable finite-statistics walkthrough with a complete historical batch control."""
import json
import math
from pathlib import Path
import sys
from batch import bootstrap_mean, percentile, run_batch

ROOT = Path(__file__).resolve().parent


def require_rejection(label, call):
    try:
        call()
    except ValueError:
        return label
    raise ValueError('invalid input accepted: ' + label)


def walkthrough():
    rejected = []
    invalid = [('nan', float('nan')), ('positive_infinity', float('inf')),
               ('negative_infinity', -float('inf')), ('boolean', True),
               ('string', '1'), ('null', None), ('oversized_integer', 10**1000)]
    for name, value in invalid:
        rejected.append(require_rejection('percentile:' + name,
                        lambda: percentile([1, value], .5)))
        rejected.append(require_rejection('bootstrap:' + name,
                        lambda: bootstrap_mean([1, value], 100)))
    for name, value in [('boolean', False), ('nan', float('nan')),
                        ('above_one', 1.1), ('below_zero', -.1)]:
        rejected.append(require_rejection('probability:' + name,
                        lambda: percentile([0, 10], value)))
    values = [-1e308, 1e308]
    expected = [-1e308, -5e307, 0, 5e307, 1e308]
    quartiles = [percentile(values, q) for q in (0, .25, .5, .75, 1)]
    if any(not math.isfinite(x) for x in quartiles) or quartiles != expected:
        raise ValueError('finite endpoint/quartile control differs')
    extreme = bootstrap_mean(values, 100)
    if (extreme != {'mean': 0.0, 'bootstrap_percentile_95': [-1e308, 1e308]}
            or values != [-1e308, 1e308]):
        raise ValueError('extreme bootstrap/input preservation differs')
    constant = bootstrap_mean([4, 4, 4], 100)
    if constant != {'mean': 4, 'bootstrap_percentile_95': [4, 4]}:
        raise ValueError('constant-sample control differs')
    # Compare complete typed JSON, including all 90 scenarios, not just means.
    generated = run_batch()
    saved = json.loads((ROOT / 'batch_results.json').read_text(encoding='utf-8'))
    canonical = lambda value: json.dumps(value, sort_keys=True, allow_nan=False)
    if canonical(generated) != canonical(saved):
        raise ValueError('historical batch evidence differs')
    result = {'synthetic': True, 'checks_passed': True,
              'rejected_cases': rejected, 'rejected_case_count': len(rejected),
              'extreme_quartiles': quartiles, 'extreme_bootstrap': extreme,
              'constant_control': constant,
              'historical_control': {'workload_seeds': 30, 'scenarios': 90,
                                     'complete_report_preserved': True},
              'limit': 'Arithmetic boundary controls, not plausible repair times or calibrated interval coverage.'}
    # Enforce finite JSON before the CLI writes any success output.
    canonical(result)
    return result


if __name__ == '__main__':
    try:
        output = json.dumps(walkthrough(), indent=2, allow_nan=False)
    except (ValueError, TypeError, OSError, OverflowError) as error:
        print('Statistics walkthrough failed: ' + str(error), file=sys.stderr)
        raise SystemExit(1)
    print(output)
