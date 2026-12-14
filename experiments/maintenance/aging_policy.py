"""Original shortest-available scheduler with an explicit waiting-age override."""
import heapq
import json
from statistics import mean
from batch import bootstrap_mean, percentile
from simulate import events, finite_number, simulate
from policy_comparison import METRICS, digest, run_policy_experiment

POLICY = 'shortest_with_aging'


def schedule_aging(jobs, technicians, threshold=60, horizon=480, *, estimates=None):
    if not finite_number(threshold) or threshold < 0:
        raise ValueError('finite nonnegative aging threshold required')
    jobs = list(jobs)
    simulate(jobs, technicians, horizon)  # Existing finite input/capacity checks.
    estimated = estimates is not None
    if estimated:
        try:
            estimates = list(estimates)
        except TypeError as error:
            raise ValueError('one finite positive estimate per input job required') from error
        if len(estimates) != len(jobs) or any(not finite_number(d) or d <= 0 for d in estimates):
            raise ValueError('one finite positive estimate per input job required')
    ranking_duration = estimates if estimated else [duration for _, duration in jobs]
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
            waiting.append(pending[index]); index += 1
        aged = [row for row in waiting if clock - row[0] >= threshold]
        selected = min(aged, key=lambda row: (row[0], ranking_duration[row[2]], row[2])) if aged else min(
            waiting, key=lambda row: (ranking_duration[row[2]], row[0], row[2]))
        waiting.remove(selected)
        arrival, duration, job_id = selected
        end = clock + duration
        if not finite_number(end):
            raise ValueError('scheduled completion exceeds finite numeric range')
        trace.append({'job_id': job_id, 'technician': tech, 'arrival': arrival, 'duration': duration,
                      'start': clock, 'end': end, 'wait': clock - arrival,
                      'selection': 'aged_fcfs' if aged else 'shortest_estimated' if estimated else 'shortest_available'})
        if estimated:
            trace[-1]['estimated_duration'] = estimates[job_id]
        heapq.heappush(available, (end, tech))
    waits = [r['wait'] for r in trace]
    long_waits = [r['wait'] for r in trace if r['duration'] > 25]
    completed = sum(r['end'] <= horizon for r in trace)
    busy = sum(max(0, min(r['end'], horizon) - min(r['start'], horizon)) for r in trace)
    metrics = {'technicians': technicians, 'arrivals': len(trace), 'completed_in_shift': completed,
               'unfinished_at_shift_end': len(trace) - completed,
               'mean_wait_minutes_all_arrivals': round(mean(waits), 2) if waits else 0,
               'utilization_in_shift': round(busy / (technicians * horizon), 4),
               'p95_wait_minutes': round(percentile(waits, .95), 4) if waits else 0,
               'max_wait_minutes': round(max(waits), 4) if waits else 0,
               'long_jobs': len(long_waits),
               'long_job_mean_wait_minutes': round(mean(long_waits), 4) if long_waits else None,
               'aged_dispatches': sum(r['selection'] == 'aged_fcfs' for r in trace)}
    return {'metrics': metrics, 'trace': trace}


def run_aging_experiment(seeds=range(30), technicians=(1, 2, 3), resamples=2000, threshold=60):
    if not finite_number(threshold) or threshold < 0:
        raise ValueError('finite nonnegative aging threshold required')
    baseline = run_policy_experiment(seeds, technicians, resamples)
    seeds, technicians = baseline['configuration']['seeds'], baseline['configuration']['technicians']
    runs, values = [], {(n, m): [] for n in technicians for m in METRICS}
    for original in baseline['runs']:
        jobs = events(original['seed'])
        scenarios = list(original['scenarios'])
        for n in technicians:
            result = schedule_aging(jobs, n, threshold)
            scenarios.append({'policy': POLICY, **result['metrics'], 'trace_sha256': digest(result['trace'])})
            for metric in METRICS:
                values[n, metric].append(result['metrics'][metric])
        runs.append({**original, 'scenarios': scenarios})
    changes = []
    for reference in ('fcfs', 'shortest_available'):
        for n in technicians:
            differences = {m: [] for m in METRICS}
            for row in runs:
                control = next(r for r in row['scenarios'] if r['policy'] == reference and r['technicians'] == n)
                aged = next(r for r in row['scenarios'] if r['policy'] == POLICY and r['technicians'] == n)
                for m in METRICS:
                    differences[m].append(aged[m] - control[m])
            changes.append({'baseline_policy': reference, 'policy': POLICY, 'technicians': n,
                            'metrics': {m: bootstrap_mean(differences[m], resamples) for m in METRICS}})
    return {'schema_version': 1, 'synthetic': True, 'baseline_report_sha256': digest(baseline),
            'configuration': {**baseline['configuration'], 'policies': ['fcfs', 'shortest_available', POLICY],
                              'aging_threshold_minutes': threshold,
                              'selection': 'At a free-technician dispatch, if any arrived waiting job has age >= threshold, choose arrival,duration,input index; otherwise duration,arrival,input index.',
                              'limit': 'No preemption, no deadline guarantee; exact durations known; identical finite jobs across policies.'},
            'summary': baseline['summary'] + [{'policy': POLICY, 'technicians': n,
                         'metrics': {m: bootstrap_mean(values[n, m], resamples) for m in METRICS}}
                        for n in technicians], 'paired_changes': changes, 'runs': runs}


if __name__ == '__main__':
    print(json.dumps(run_aging_experiment(), indent=2, allow_nan=False))
