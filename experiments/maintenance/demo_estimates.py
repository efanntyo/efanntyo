"""Hand-calculated synthetic estimate-error example; no fitted forecast model."""
import json
from aging_policy import schedule_aging


def walkthrough():
    jobs = [(0, 10), (1, 30), (2, 2)]
    perfect = schedule_aging(jobs, 1)
    estimated = schedule_aging(jobs, 1, estimates=[10, 1, 20])
    if ([r['job_id'] for r in perfect['trace']] != [0, 2, 1]
            or [r['wait'] for r in perfect['trace']] != [0, 8, 11]
            or [r['job_id'] for r in estimated['trace']] != [0, 1, 2]
            or [r['wait'] for r in estimated['trace']] != [0, 9, 38]):
        raise ValueError('hand-calculated dispatch or waiting mismatch')
    for result in (perfect, estimated):
        if sum(r['duration'] for r in result['trace']) != 42:
            raise ValueError('actual repair work changed')
        for row in result['trace']:
            if row['end'] - row['start'] != jobs[row['job_id']][1]:
                raise ValueError('estimate incorrectly used as actual service time')
    return {'synthetic': True, 'technicians': 1, 'threshold_minutes': 60,
            'actual_repair_minutes': 42, 'perfect_duration_control': perfect,
            'supplied_estimate_case': estimated, 'checks_passed': True,
            'limit': 'Three hand-authored jobs, not a multi-seed error model or operational forecast.'}


if __name__ == '__main__':
    print(json.dumps(walkthrough(), indent=2, allow_nan=False))
