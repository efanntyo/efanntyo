"""Paired aging-threshold sweep on identical synthetic repair workloads."""
import json
from aging_policy import run_aging_experiment, schedule_aging
from batch import bootstrap_mean
from policy_comparison import METRICS, digest
from simulate import events, finite_number


def run_threshold_experiment(seeds=range(30), technicians=(1, 2, 3), resamples=2000,
                             thresholds=(30, 60, 120)):
    thresholds = list(thresholds)
    if (len(thresholds) < 2 or any(not finite_number(t) or t < 0 for t in thresholds)
            or len(set(thresholds)) != len(thresholds) or 60 not in thresholds):
        raise ValueError('distinct finite nonnegative thresholds including 60 required')
    thresholds = sorted(thresholds)
    baseline = run_aging_experiment(seeds, technicians, resamples)
    config = baseline['configuration']
    runs = []
    for original in baseline['runs']:
        jobs = events(original['seed'])
        scenarios = []
        for threshold in thresholds:
            for n in config['technicians']:
                result = schedule_aging(jobs, n, threshold)
                scenarios.append({'threshold_minutes': threshold, 'technicians': n,
                                  **{m: result['metrics'][m] for m in METRICS},
                                  'aged_dispatches': result['metrics']['aged_dispatches'],
                                  'trace_sha256': digest(result['trace'])})
        runs.append({'seed': original['seed'], 'workload_sha256': original['workload_sha256'],
                     'scenarios': scenarios})
    summary, changes = [], []
    for threshold in thresholds:
        for n in config['technicians']:
            selected = [next(s for s in row['scenarios'] if s['threshold_minutes'] == threshold
                             and s['technicians'] == n) for row in runs]
            controls = [next(s for s in row['scenarios'] if s['threshold_minutes'] == 60
                             and s['technicians'] == n) for row in runs]
            summary.append({'threshold_minutes': threshold, 'technicians': n,
                            'metrics': {m: bootstrap_mean([s[m] for s in selected], resamples)
                                        for m in METRICS}})
            if threshold != 60:
                changes.append({'baseline_threshold_minutes': 60, 'threshold_minutes': threshold,
                                'technicians': n, 'metrics': {
                                    m: bootstrap_mean([s[m] - c[m] for s, c in zip(selected, controls)], resamples)
                                    for m in METRICS}})
    return {'schema_version': 1, 'synthetic': True, 'aging_baseline_sha256': digest(baseline),
            'configuration': {**config, 'thresholds_minutes': thresholds,
                              'comparison': 'threshold minus 60 on paired seeds; pointwise intervals, not simultaneous or individual wait bounds'},
            'summary': summary, 'paired_changes': changes, 'runs': runs}


if __name__ == '__main__':
    print(json.dumps(run_threshold_experiment(), indent=2, allow_nan=False))
