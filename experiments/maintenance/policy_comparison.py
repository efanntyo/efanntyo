"""Original paired FCFS/shortest-available-repair experiment; exact durations are known."""
import argparse
import hashlib
import heapq
import json
from statistics import mean
from batch import bootstrap_mean, percentile
from simulate import events, finite_number, simulate

POLICIES = ('fcfs', 'shortest_available')
METRICS = ('mean_wait_minutes_all_arrivals', 'max_wait_minutes', 'long_job_mean_wait_minutes')


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def schedule(jobs, technicians, policy='fcfs', horizon=480):
    """Nonpreemptive, work-conserving schedule; preserve job identities in dispatch order."""
    if policy not in POLICIES:
        raise ValueError('unknown scheduling policy')
    jobs = list(jobs)
    simulate(jobs, technicians, horizon)  # Share existing finite-domain/capacity validation.
    pending = sorted((a, d, i) for i, (a, d) in enumerate(jobs) if a < horizon)
    available = [(0.0, tech) for tech in range(technicians)]
    heapq.heapify(available)
    waiting, trace, index, clock = [], [], 0, 0.0
    while index < len(pending) or waiting:
        free, tech = heapq.heappop(available)
        clock = max(clock, free)
        if not waiting:
            clock = max(clock, pending[index][0])
        while index < len(pending) and pending[index][0] <= clock:
            arrival, duration, job_id = pending[index]
            priority = (arrival, duration, job_id) if policy == 'fcfs' else (duration, arrival, job_id)
            heapq.heappush(waiting, (priority, arrival, duration, job_id))
            index += 1
        _, arrival, duration, job_id = heapq.heappop(waiting)
        end = clock + duration
        if not finite_number(end):
            raise ValueError('scheduled completion exceeds finite numeric range')
        trace.append({'job_id': job_id, 'technician': tech, 'arrival': arrival,
                      'duration': duration, 'start': clock, 'end': end, 'wait': clock - arrival})
        heapq.heappush(available, (end, tech))
    waits = [r['wait'] for r in trace]
    long_waits = [r['wait'] for r in trace if r['duration'] > 25]
    completed = sum(r['end'] <= horizon for r in trace)
    busy = sum(max(0, min(r['end'], horizon) - min(r['start'], horizon)) for r in trace)
    metrics = {'technicians': technicians, 'arrivals': len(trace), 'completed_in_shift': completed,
               'unfinished_at_shift_end': len(trace) - completed,
               'mean_wait_minutes_all_arrivals': round(mean(waits), 2) if waits else 0,
               'utilization_in_shift': round(busy / (technicians * horizon), 4)}
    baseline_metrics = dict(metrics)
    metrics.update({'p95_wait_minutes': round(percentile(waits, .95), 4) if waits else 0,
                    'max_wait_minutes': round(max(waits), 4) if waits else 0,
                    'long_jobs': len(long_waits),
                    'long_job_mean_wait_minutes': round(mean(long_waits), 4) if long_waits else None})
    return {'baseline_metrics': baseline_metrics, 'metrics': metrics, 'trace': trace}


def run_policy_experiment(seeds=range(30), technicians=(1, 2, 3), resamples=2000):
    seeds, technicians = list(seeds), list(technicians)
    if len(seeds) < 2 or any(type(s) is not int or s < 0 for s in seeds) or len(set(seeds)) != len(seeds):
        raise ValueError('provide at least two distinct nonnegative integer seeds')
    if not technicians or any(type(n) is not int or n < 1 for n in technicians) or len(set(technicians)) != len(technicians):
        raise ValueError('provide distinct positive technician counts')
    if type(resamples) is not int or resamples < 100:
        raise ValueError('at least 100 bootstrap resamples required')
    seeds, technicians = sorted(seeds), sorted(technicians)
    runs, fcfs_runs = [], []
    values = {(p, n, m): [] for p in POLICIES for n in technicians for m in METRICS}
    for seed in seeds:
        jobs = events(seed=seed)
        scenarios, baseline = [], []
        for policy in POLICIES:
            for n in technicians:
                result = schedule(jobs, n, policy)
                if policy == 'fcfs':
                    reference = simulate(jobs, n)
                    if result['baseline_metrics'] != reference:
                        raise ValueError('FCFS differs from independent simulator')
                    baseline.append(reference)
                scenarios.append({'policy': policy, **result['metrics'], 'trace_sha256': digest(result['trace'])})
                for metric in METRICS:
                    value = result['metrics'][metric]
                    if value is None:
                        raise ValueError('protocol requires long jobs in every seed')
                    values[policy, n, metric].append(value)
        runs.append({'seed': seed, 'workload_sha256': digest(jobs),
                     'service_total_minutes': round(sum(d for _, d in jobs), 6), 'scenarios': scenarios})
        fcfs_runs.append({'seed': seed, 'scenarios': baseline})
    return {'schema_version': 1, 'synthetic': True,
            'configuration': {'seeds': seeds, 'technicians': technicians, 'policies': list(POLICIES),
                              'horizon_minutes': 480, 'jobs_per_seed': 40, 'long_job_threshold_minutes': 25,
                              'bootstrap_resamples': resamples, 'bootstrap_seed': 20261130,
                              'pairing': 'identical arrival/duration pairs and capacities within each seed; reorder only waiting jobs',
                              'assumption': 'exact repair duration known at arrival; no preemption or future-arrival lookahead',
                              'ties': 'FCFS arrival,duration,input index; shortest duration,arrival,input index; lowest technician ID',
                              'interval': 'pointwise seed-mean percentile bootstrap; paired seed differences',
                              'precision': 'mean waits rounded to .01 minutes before bootstrap; max/long-job means to .0001; raw trace hashing'},
            'summary': [{'policy': p, 'technicians': n,
                         'metrics': {m: bootstrap_mean(values[p, n, m], resamples) for m in METRICS}}
                        for p in POLICIES for n in technicians],
            'paired_changes': [{'baseline_policy': 'fcfs', 'policy': 'shortest_available', 'technicians': n,
                                'metrics': {m: bootstrap_mean([b - a for a, b in zip(values['fcfs', n, m], values['shortest_available', n, m])], resamples)
                                            for m in METRICS}} for n in technicians],
            'fcfs_baseline_runs': fcfs_runs, 'runs': runs}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seeds', nargs='+', type=int, default=list(range(30)))
    parser.add_argument('--resamples', type=int, default=2000)
    args = parser.parse_args()
    print(json.dumps(run_policy_experiment(args.seeds, resamples=args.resamples), indent=2, allow_nan=False))
