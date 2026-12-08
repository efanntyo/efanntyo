"""Paired arrival-pattern sensitivity with identical repair work and service order."""
import argparse
import json
from statistics import mean
from batch import bootstrap_mean
from simulate import events, simulate

MODELS = ('uniform', 'regular', 'two_bursts')


def workloads(seed):
    jobs = events(seed=seed)
    if len(jobs) != 40 or any(not 0 <= a < 480 for a, _ in jobs):
        raise ValueError('arrival protocol requires 40 arrivals inside [0, 480)')
    return {'uniform': jobs,
            'regular': [(6 + 12 * i, d) for i, (_, d) in enumerate(jobs)],
            'two_bursts': [(90 + a / 4 if a < 240 else 330 + (a - 240) / 4, d)
                           for a, d in jobs]}


def run_arrival_experiment(seeds=range(30), technicians=(1, 2, 3), resamples=2000):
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
    totals, arrival_means = [], {model: [] for model in MODELS}
    for seed in seeds:
        variants = workloads(seed)
        total = sum(d for _, d in variants['uniform'])
        totals.append(total)
        for model in MODELS:
            jobs = variants[model]
            if [d for _, d in jobs] != [d for _, d in variants['uniform']]:
                raise ValueError('repair work/order changed between arrival models')
            scenarios = [simulate(jobs, n) for n in technicians]
            arrival_mean = mean(a for a, _ in jobs)
            arrival_means[model].append(arrival_mean)
            runs.append({'seed': seed, 'model': model, 'service_total_minutes': round(total, 6),
                         'arrival_mean_minutes': round(arrival_mean, 6),
                         'arrival_range_minutes': [round(jobs[0][0], 6), round(jobs[-1][0], 6)],
                         'scenarios': scenarios})
            for n, scenario in zip(technicians, scenarios):
                waits[model, n].append(scenario['mean_wait_minutes_all_arrivals'])
    return {'schema_version': 1, 'synthetic': True,
            'configuration': {'seeds': seeds, 'technicians': technicians, 'jobs_per_seed': 40,
                              'horizon_minutes': 480, 'bootstrap_resamples': resamples,
                              'bootstrap_seed': 20261130, 'input_wait_precision_minutes': 0.01,
                              'models': {'uniform': 'original sorted uniform arrivals in [0,480)',
                                         'regular': '6+12*i minutes for i=0..39',
                                         'two_bursts': '90+a/4 if a<240; 330+(a-240)/4 otherwise'},
                              'pairing': 'same repair durations in original arrival-rank order; monotone time mapping; same jobs across capacities',
                              'interval': 'pointwise percentile bootstrap of seed means; differences paired by seed'},
            'common_service_totals': {'mean_minutes': round(mean(totals), 6),
                                      'minimum_minutes': round(min(totals), 6),
                                      'maximum_minutes': round(max(totals), 6)},
            'arrival_means': [{'model': model, 'mean_minutes': round(mean(arrival_means[model]), 6),
                               'minimum_minutes': round(min(arrival_means[model]), 6),
                               'maximum_minutes': round(max(arrival_means[model]), 6)} for model in MODELS],
            'summary': [{'model': model, 'technicians': n,
                         'wait_minutes': bootstrap_mean(waits[model, n], resamples)}
                        for model in MODELS for n in technicians],
            'paired_changes': [{'model': model, 'baseline_model': 'uniform', 'technicians': n,
                                'wait_change_minutes': bootstrap_mean(
                                    [a - b for a, b in zip(waits[model, n], waits['uniform', n])], resamples)}
                               for model in MODELS if model != 'uniform' for n in technicians],
            'runs': runs}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seeds', type=int, nargs='+', default=list(range(30)))
    parser.add_argument('--technicians', type=int, nargs='+', default=[1, 2, 3])
    parser.add_argument('--resamples', type=int, default=2000)
    args = parser.parse_args()
    print(json.dumps(run_arrival_experiment(args.seeds, args.technicians, args.resamples),
                     indent=2, allow_nan=False))
