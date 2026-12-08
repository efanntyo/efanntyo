"""Inspect paired job-level policy effects against saved workload and raw trace hashes."""
import argparse
import json
from pathlib import Path
from statistics import mean
from policy_comparison import POLICIES, digest, schedule
from simulate import events

ROOT = Path(__file__).resolve().parent


def compare_traces(jobs, results, record, technicians):
    if digest(jobs) != record['workload_sha256']:
        raise ValueError('workload differs from saved policy report')
    indexed = {}
    for policy in POLICIES:
        result = results[policy]
        saved = [r for r in record['scenarios'] if r['policy'] == policy and r['technicians'] == technicians]
        if len(saved) != 1 or saved[0] != {'policy': policy, **result['metrics'], 'trace_sha256': digest(result['trace'])}:
            raise ValueError('schedule or metrics differ from saved policy report')
        if any(type(r['job_id']) is not int for r in result['trace']):
            raise ValueError('job identity must be a plain integer')
        by_id = {r['job_id']: r for r in result['trace']}
        if len(by_id) != len(jobs) or len(result['trace']) != len(jobs) or set(by_id) != set(range(len(jobs))):
            raise ValueError('schedule must retain every workload job exactly once')
        for row in by_id.values():
            arrival, duration = jobs[row['job_id']]
            if ((row['arrival'], row['duration']) != (arrival, duration)
                    or type(row['technician']) is not int or not 0 <= row['technician'] < technicians
                    or row['start'] < arrival or row['end'] != row['start'] + duration
                    or row['wait'] != row['start'] - arrival):
                raise ValueError('invalid job identity or timing in schedule')
        for tech in range(technicians):
            owned = sorted((r for r in by_id.values() if r['technician'] == tech), key=lambda r: r['start'])
            if any(a['end'] > b['start'] for a, b in zip(owned, owned[1:])):
                raise ValueError('technician service intervals overlap')
        indexed[policy] = by_id
    comparisons = []
    for job_id, (arrival, duration) in enumerate(jobs):
        fcfs, shortest = indexed['fcfs'][job_id], indexed['shortest_available'][job_id]
        comparisons.append({'job_id': job_id, 'arrival_minutes': round(arrival, 6),
                            'duration_minutes': round(duration, 6), 'long_job': duration > 25,
                            'fcfs_wait_minutes': round(fcfs['wait'], 6),
                            'shortest_wait_minutes': round(shortest['wait'], 6),
                            'wait_change_minutes': round(shortest['wait'] - fcfs['wait'], 6)})
    # Select from every job in the fixed seed, not from the most dramatic of 30 seeds.
    most_delayed = max(comparisons, key=lambda r: (r['wait_change_minutes'], -r['job_id']))
    raw_changes = [indexed['shortest_available'][i]['wait'] - indexed['fcfs'][i]['wait'] for i in range(len(jobs))]
    return {'checks_passed': True, 'synthetic': True, 'seed': record['seed'], 'technicians': technicians,
            'job_count': len(jobs), 'trace_hashes_match_saved_report': True,
            'service_total_minutes': round(sum(d for _, d in jobs), 6),
            'per_policy_metrics': {p: results[p]['metrics'] for p in POLICIES},
            'mean_paired_job_wait_change_minutes': round(mean(raw_changes), 6),
            'most_delayed_job': most_delayed,
            'jobs': comparisons, 'raw_traces': {p: results[p]['trace'] for p in POLICIES}}


def inspect(seed=0, technicians=2):
    report = json.loads((ROOT / 'policy_comparison_results.json').read_text(encoding='utf-8'))
    if type(seed) is not int or type(technicians) is not int or technicians not in report['configuration']['technicians']:
        raise ValueError('seed/technicians must select a saved scenario')
    records = [r for r in report['runs'] if r['seed'] == seed]
    if len(records) != 1:
        raise ValueError('seed must select exactly one saved workload')
    jobs = events(seed)
    results = {p: schedule(jobs, technicians, p) for p in POLICIES}
    return compare_traces(jobs, results, records[0], technicians)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed', type=int, default=0)
    parser.add_argument('--technicians', type=int, default=2)
    parser.add_argument('--full', action='store_true', help='include job comparisons and raw dispatch traces')
    args = parser.parse_args()
    try:
        result = inspect(args.seed, args.technicians)
        if not args.full:
            result.pop('jobs')
            result.pop('raw_traces')
    except (ValueError, KeyError, TypeError, OSError) as error:
        raise SystemExit(f'Policy trace walkthrough failed: {error}') from error
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
