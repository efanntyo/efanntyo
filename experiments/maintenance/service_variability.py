"""Paired repair-duration sensitivity with unchanged synthetic arrival times."""
import argparse
import json
from statistics import mean
from batch import bootstrap_mean
from simulate import events, simulate

MODELS = ('uniform', 'constant', 'two_point')


def workloads(seed):
    jobs = events(seed=seed)
    return {'uniform': jobs,
            'constant': [(a, 25.0) for a, _ in jobs],
            'two_point': [(a, 10.0 if duration < 25 else 40.0) for a, duration in jobs]}


def run_service_experiment(seeds=range(30), technicians=(1, 2, 3), resamples=2000):
    seeds, technicians = list(seeds), list(technicians)
    if len(seeds) < 2 or any(type(s) is not int or s < 0 for s in seeds) or len(set(seeds)) != len(seeds):
        raise ValueError('provide at least two distinct nonnegative integer seeds')
    if not technicians or any(type(n) is not int or n < 1 for n in technicians) or len(set(technicians)) != len(technicians):
        raise ValueError('provide distinct positive technician counts')
    if type(resamples) is not int or resamples < 100:
        raise ValueError('at least 100 bootstrap resamples required')
    seeds, technicians = sorted(seeds), sorted(technicians)
    runs = []
    waits = {(model, n): [] for model in MODELS for n in technicians}
    totals = {model: [] for model in MODELS}
    for seed in seeds:
        variants = workloads(seed)
        for model in MODELS:
            jobs = variants[model]
            scenarios = [simulate(jobs, n) for n in technicians]
            total = sum(duration for _, duration in jobs)
            totals[model].append(total)
            runs.append({'seed': seed, 'model': model, 'service_total_minutes': round(total, 6),
                         'scenarios': scenarios})
            for n, scenario in zip(technicians, scenarios):
                waits[model, n].append(scenario['mean_wait_minutes_all_arrivals'])
    return {'schema_version': 1, 'synthetic': True,
            'configuration': {'seeds': seeds, 'technicians': technicians, 'jobs_per_seed': 40,
                              'horizon_minutes': 480, 'bootstrap_resamples': resamples,
                              'bootstrap_seed': 20261130, 'input_wait_precision_minutes': 0.01,
                              'models': {'uniform': {'mean_minutes': 25, 'variance_minutes_squared': 75},
                                         'constant': {'mean_minutes': 25, 'variance_minutes_squared': 0},
                                         'two_point': {'mean_minutes': 25, 'variance_minutes_squared': 225}},
                              'pairing': 'same arrivals per seed; two-point uses uniform-duration draw below/above25; same jobs across capacities'},
            'service_totals': [{'model': model, 'mean_minutes': round(mean(totals[model]), 6),
                                'minimum_minutes': round(min(totals[model]), 6),
                                'maximum_minutes': round(max(totals[model]), 6)} for model in MODELS],
            'summary': [{'model': model, 'technicians': n,
                         'wait_minutes': bootstrap_mean(waits[model, n], resamples)}
                        for model in MODELS for n in technicians],
            'paired_changes': [{'model': model, 'baseline_model': 'uniform', 'technicians': n,
                                'wait_change_minutes': bootstrap_mean(
                                    [a-b for a, b in zip(waits[model, n], waits['uniform', n])], resamples)}
                               for model in MODELS if model != 'uniform' for n in technicians],
            'runs': runs}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seeds', type=int, nargs='+', default=list(range(30)))
    parser.add_argument('--technicians', type=int, nargs='+', default=[1, 2, 3])
    parser.add_argument('--resamples', type=int, default=2000)
    args = parser.parse_args()
    print(json.dumps(run_service_experiment(args.seeds, args.technicians, args.resamples),
                     indent=2, allow_nan=False))
