"""Paired multi-seed capacity experiment with bootstrap intervals for mean wait."""
import argparse
import json
import math
import random
from statistics import mean
from simulate import events, simulate, finite_number


def percentile(values, probability):
    """Linear interpolation at (n - 1) * probability, including both endpoints."""
    values = list(values)
    if (not values or any(not finite_number(v) for v in values)
            or not finite_number(probability) or not 0 <= probability <= 1):
        raise ValueError('finite numeric observations and probability in [0, 1] required')
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    fraction = position - lower
    a, b = ordered[lower], ordered[upper]
    if a < 0 < b:
        # Subtracting opposite finite extremes can overflow; weighted terms cannot.
        return a * (1 - fraction) + b * fraction
    return a + (b - a) * fraction


def bootstrap_mean(values, resamples=2000, seed=20261130):
    if len(values) < 2 or type(resamples) is not int or resamples < 100:
        raise ValueError('at least two observations and 100 bootstrap resamples required')
    if any(not finite_number(v) for v in values):
        raise ValueError('finite plain integer/float observations required')
    rng = random.Random(seed)
    draws = [mean(rng.choices(values, k=len(values))) for _ in range(resamples)]
    return {'mean': round(mean(values), 4),
            'bootstrap_percentile_95': [round(percentile(draws, p), 4) for p in (.025, .975)]}


def run_batch(seeds=range(30), technicians=(1, 2, 3), resamples=2000, bootstrap_seed=20261130):
    seeds, technicians = list(seeds), list(technicians)
    if (len(seeds) < 2 or any(type(s) is not int for s in seeds)
            or len(set(seeds)) != len(seeds)):
        raise ValueError('provide at least two distinct integer workload seeds')
    if (len(technicians) < 2 or any(type(n) is not int or n < 1 for n in technicians)
            or len(set(technicians)) != len(technicians)):
        raise ValueError('provide at least two distinct positive technician counts')
    seeds, technicians = sorted(seeds), sorted(technicians)
    rows = []
    for seed in seeds:
        jobs = events(seed=seed)
        rows.append({'seed': seed, 'scenarios': [simulate(jobs, n) for n in technicians]})
    waits = {n: [r['scenarios'][i]['mean_wait_minutes_all_arrivals'] for r in rows]
             for i, n in enumerate(technicians)}
    summary = [{'technicians': n, 'wait_minutes': bootstrap_mean(waits[n], resamples, bootstrap_seed)}
               for n in technicians]
    baseline = technicians[0]
    paired = [{'baseline_technicians': baseline, 'comparison_technicians': n,
               'wait_reduction_minutes': bootstrap_mean(
                   [a - b for a, b in zip(waits[baseline], waits[n])], resamples, bootstrap_seed)}
              for n in technicians[1:]]
    return {'schema_version': 1, 'synthetic': True,
            'configuration': {'seeds': seeds, 'technicians': technicians, 'horizon_minutes': 480,
                              'jobs_per_seed': 40, 'bootstrap_seed': bootstrap_seed,
                              'bootstrap_resamples': resamples,
                              'interval': 'percentile bootstrap of the seed-level mean; paired seed resampling for differences',
                              'input_wait_precision_minutes': 0.01},
            'summary': summary, 'paired_comparisons': paired, 'runs': rows}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seeds', type=int, nargs='+', default=list(range(30)))
    parser.add_argument('--resamples', type=int, default=2000)
    args = parser.parse_args()
    print(json.dumps(run_batch(args.seeds, resamples=args.resamples), indent=2, allow_nan=False))
