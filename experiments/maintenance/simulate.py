"""Synthetic finite-horizon repair queue; no company operational data."""
import argparse
import heapq
import json
import random
from statistics import mean

def events(seed=42, horizon=480, count=40):
    rng = random.Random(seed)
    return sorted((rng.uniform(0, horizon), rng.uniform(10, 40)) for _ in range(count))

def simulate(jobs, technicians, horizon=480):
    if type(technicians) is not int or technicians < 1 or horizon <= 0:
        raise ValueError('positive technician count and horizon required')
    available = [0.0] * technicians
    heapq.heapify(available)
    waits, busy, completed = [], 0.0, 0
    for arrival, duration in sorted(jobs):
        if arrival < 0 or duration <= 0:
            raise ValueError('arrival must be nonnegative and duration positive')
        if arrival >= horizon:
            continue
        start = max(arrival, heapq.heappop(available))
        end = start + duration
        heapq.heappush(available, end)
        waits.append(start - arrival)
        busy += max(0, min(end, horizon) - min(start, horizon))
        completed += end <= horizon
    return {'technicians': technicians, 'arrivals': len(waits), 'completed_in_shift': completed,
            'unfinished_at_shift_end': len(waits) - completed,
            'mean_wait_minutes_all_arrivals': round(mean(waits), 2) if waits else 0,
            'utilization_in_shift': round(busy / (technicians * horizon), 4)}

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--seed', type=int, default=42)
    args = parser.parse_args()
    jobs = events(seed=args.seed)
    print(json.dumps({'seed': args.seed, 'horizon_minutes': 480, 'synthetic': True,
                      'scenarios': [simulate(jobs, n) for n in (1, 2, 3)]}, indent=2))
