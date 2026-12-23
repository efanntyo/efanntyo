"""Synthetic finite-horizon repair queue; no company operational data."""
import argparse
import heapq
import json
import math
import random
from statistics import mean

def events(seed=42, horizon=480, count=40):
    if not finite_number(horizon) or horizon <= 0:
        raise ValueError('finite positive generation horizon required')
    if type(count) is not int or count < 0:
        raise ValueError('plain nonnegative integer job count required')
    rng = random.Random(seed)
    return sorted((rng.uniform(0, horizon), rng.uniform(10, 40)) for _ in range(count))

def finite_number(value):
    """Accept plain finite integer/float minutes, excluding booleans."""
    try:
        return type(value) in (int, float) and math.isfinite(value)
    except OverflowError:
        return False

def simulate(jobs, technicians, horizon=480):
    if (type(technicians) is not int or technicians < 1
            or not finite_number(horizon) or horizon <= 0):
        raise ValueError('positive integer technician count and finite positive horizon required')
    try:
        capacity = technicians * horizon
    except OverflowError as error:
        raise ValueError('technician capacity exceeds finite numeric range') from error
    if not finite_number(capacity):
        raise ValueError('technician capacity exceeds finite numeric range')
    checked = []
    for arrival, duration in jobs:
        if (not finite_number(arrival) or arrival < 0
                or not finite_number(duration) or duration <= 0):
            raise ValueError('finite nonnegative arrival and finite positive duration required')
        checked.append((arrival, duration))
    available = [0.0] * technicians
    heapq.heapify(available)
    waits, busy, completed = [], 0.0, 0
    for arrival, duration in sorted(checked):
        if arrival >= horizon:
            continue
        start = max(arrival, heapq.heappop(available))
        end = start + duration
        if not finite_number(end):
            raise ValueError('scheduled completion exceeds finite numeric range')
        heapq.heappush(available, end)
        waits.append(start - arrival)
        busy += max(0, min(end, horizon) - min(start, horizon))
        completed += end <= horizon
    return {'technicians': technicians, 'arrivals': len(waits), 'completed_in_shift': completed,
            'unfinished_at_shift_end': len(waits) - completed,
            'mean_wait_minutes_all_arrivals': round(mean(waits), 2) if waits else 0,
            'utilization_in_shift': round(busy / capacity, 4)}

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--seed', type=int, default=42)
    args = parser.parse_args()
    jobs = events(seed=args.seed)
    print(json.dumps({'seed': args.seed, 'horizon_minutes': 480, 'synthetic': True,
                      'scenarios': [simulate(jobs, n) for n in (1, 2, 3)]}, indent=2))
