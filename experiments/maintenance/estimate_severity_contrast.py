"""Direct high-minus-low contrasts of the paired replicated severity experiment."""
import json
import math
from statistics import mean
from batch import bootstrap_mean
from estimate_errors import METRICS
from estimate_replications import run_experiment
from policy_comparison import digest


def build_contrast(source, low=0.25, high=0.5):
    """Average matched error-draw differences within each workload before bootstrap."""
    config = source['configuration']
    if (type(low) not in (int, float) or type(high) not in (int, float)
            or not 0 < low < high < 1
            or low not in config['amplitudes'] or high not in config['amplitudes']):
        raise ValueError('two observed amplitudes with 0 < low < high < 1 required')
    seeds, capacities = config['seeds'], config['technicians']
    if len(seeds) < 2 or len(set(seeds)) != len(seeds):
        raise ValueError('distinct workload seeds required')
    rows = {r['seed']: r for r in source['runs']}
    if len(rows) != len(source['runs']) or set(rows) != set(seeds):
        raise ValueError('workload coverage differs from configuration')
    replicates = config['error_replicates']
    if type(replicates) is not int or replicates < 2:
        raise ValueError('at least two error replicates required')
    runs = []
    for seed in seeds:
        row = rows[seed]
        paired = []
        for n in capacities:
            selected = [s for s in row['scenarios']
                        if s['amplitude'] in (low, high) and s['technicians'] == n]
            if any(type(s['replicate']) is not int for s in selected):
                raise ValueError('integer error replicate required')
            indexed = {(s['amplitude'], s['replicate']): s for s in selected}
            expected = {(a, r) for a in (low, high) for r in range(replicates)}
            if len(indexed) != len(selected) or set(indexed) != expected:
                raise ValueError('missing or duplicate severity/replicate pair')
            differences = []
            for r in range(replicates):
                a, b = indexed[low, r], indexed[high, r]
                if a['actual_repair_minutes'] != b['actual_repair_minutes']:
                    raise ValueError('paired repair workload changed')
                if any(type(s[m]) not in (int, float) or not math.isfinite(s[m])
                       for s in (a, b) for m in METRICS):
                    raise ValueError('finite paired metrics required')
                differences.append({'replicate': r,
                                    'metrics': {m: b[m] - a[m] for m in METRICS}})
            paired.append({'technicians': n, 'replicate_differences': differences,
                           'metrics': {m: mean(d['metrics'][m] for d in differences)
                                       for m in METRICS}})
        runs.append({'seed': seed, 'workload_sha256': row['workload_sha256'],
                     'paired_changes': paired})
    summary = []
    for i, n in enumerate(capacities):
        summary.append({'technicians': n, 'workload_count': len(seeds),
                        'metrics': {m: bootstrap_mean(
                            [r['paired_changes'][i]['metrics'][m] for r in runs],
                            config['bootstrap_resamples'], config['bootstrap_seed'])
                                    for m in METRICS}})
    return {'schema_version': 1, 'synthetic': True, 'source_sha256': digest(source),
            'source_scenario_count': sum(len(r['scenarios']) for r in source['runs']),
            'configuration': {'low_amplitude': low, 'high_amplitude': high,
                              'seeds': seeds, 'technicians': capacities,
                              'error_replicates': replicates,
                              'bootstrap_resamples': config['bootstrap_resamples'],
                              'bootstrap_seed': config['bootstrap_seed'],
                              'comparison': 'high minus low within matched workload/capacity/error replicate; mean across error draws, then pointwise percentile bootstrap across workload means'},
            'summary': summary, 'runs': runs}


if __name__ == '__main__':
    print(json.dumps(build_contrast(run_experiment()), indent=2, allow_nan=False))
