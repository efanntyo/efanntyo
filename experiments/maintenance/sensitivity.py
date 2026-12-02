"""Job-count sensitivity under the existing synthetic FCFS queue model."""
import argparse
import json
from batch import bootstrap_mean
from simulate import events, simulate


def run_sensitivity(seeds=range(30), job_counts=(20, 40, 60), technicians=(1, 2, 3),
                    baseline_count=40, resamples=2000, bootstrap_seed=20261130):
    seeds, job_counts, technicians = map(list, (seeds, job_counts, technicians))
    if len(seeds) < 2 or any(type(s) is not int or s < 0 for s in seeds) or len(set(seeds)) != len(seeds):
        raise ValueError('provide at least two distinct nonnegative integer seeds')
    for name, values in [('job_counts', job_counts), ('technicians', technicians)]:
        if not values or any(type(x) is not int or x < 1 for x in values) or len(set(values)) != len(values):
            raise ValueError(f'{name} must contain distinct positive integers')
    if type(baseline_count) is not int or baseline_count not in job_counts:
        raise ValueError('baseline_count must be included in job_counts')
    if type(resamples) is not int or resamples < 100:
        raise ValueError('at least 100 bootstrap resamples required')
    seeds, job_counts, technicians = map(sorted, (seeds, job_counts, technicians))
    rows, waits = [], {}
    for count in job_counts:
        for seed in seeds:
            # events regenerates the same RNG draw prefix, before sorting by arrival.
            jobs = events(seed=seed, count=count)
            scenarios = [simulate(jobs, n) for n in technicians]
            rows.append({'seed': seed, 'job_count': count, 'scenarios': scenarios})
            for n, result in zip(technicians, scenarios):
                waits.setdefault((count, n), []).append(result['mean_wait_minutes_all_arrivals'])
    summary = [{'job_count': count, 'technicians': n,
                'wait_minutes': bootstrap_mean(waits[count, n], resamples, bootstrap_seed)}
               for count in job_counts for n in technicians]
    changes = [{'job_count': count, 'baseline_job_count': baseline_count, 'technicians': n,
                'mean_wait_change_minutes': bootstrap_mean(
                    [a-b for a, b in zip(waits[count, n], waits[baseline_count, n])],
                    resamples, bootstrap_seed)}
               for count in job_counts if count != baseline_count for n in technicians]
    return {'schema_version': 1, 'synthetic': True,
            'configuration': {'seeds': seeds, 'job_counts': job_counts, 'technicians': technicians,
                              'baseline_job_count': baseline_count, 'horizon_minutes': 480,
                              'arrival_distribution': 'uniform over shift',
                              'service_minutes': {'distribution': 'uniform', 'minimum': 10, 'maximum': 40},
                              'pairing': 'nested RNG draw prefixes across counts; identical jobs across capacities within seed/count',
                              'bootstrap_resamples': resamples, 'bootstrap_seed': bootstrap_seed,
                              'input_wait_precision_minutes': 0.01},
            'summary': summary, 'paired_changes': changes, 'runs': rows}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seeds', type=int, nargs='+', default=list(range(30)))
    parser.add_argument('--job-counts', type=int, nargs='+', default=[20, 40, 60])
    parser.add_argument('--technicians', type=int, nargs='+', default=[1, 2, 3])
    parser.add_argument('--baseline-count', type=int, default=40)
    parser.add_argument('--resamples', type=int, default=2000)
    args = parser.parse_args()
    print(json.dumps(run_sensitivity(args.seeds, args.job_counts, args.technicians,
                                    args.baseline_count, args.resamples), indent=2, allow_nan=False))
