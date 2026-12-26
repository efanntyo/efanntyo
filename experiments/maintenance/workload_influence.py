"""Descriptive leave-one-workload influence for the finite stream/count study."""
import argparse
import json
import math
from pathlib import Path
from statistics import mean
from estimate_errors import METRICS
from policy_comparison import digest
from stream_count_study import run_study

ROOT = Path(__file__).resolve().parent


def analyze(report):
    rows = report['workloads']
    seeds = report['configuration']['seeds']
    streams = report['configuration']['streams']
    if (len(seeds) < 3 or len(set(seeds)) != len(seeds)
            or any(type(s) is not int or s < 0 for s in seeds)
            or len(streams) < 2 or len(set(streams)) != len(streams)
            or any(type(s) is not int or s < 0 for s in streams)
            or [r['seed'] for r in rows] != seeds
            or report['workload_inference_units'] != len(seeds)):
        raise ValueError('distinct ordered workload identities and selected streams required')
    for row in rows:
        changes = row['stream_count_changes']
        if [c['stream'] for c in changes] != streams:
            raise ValueError('selected stream identities differ')
        for metric in METRICS:
            values = [c['metrics'][metric] for c in changes]
            aggregate = row['mean_across_selected_streams'][metric]
            if any(type(x) not in (int, float) or not math.isfinite(x) for x in values + [aggregate]):
                raise ValueError('finite numeric workload changes required')
            if aggregate != mean(values):
                raise ValueError('within-workload selected-stream mean differs')
    result = {}
    for metric in METRICS:
        values = [r['mean_across_selected_streams'][metric] for r in rows]
        center = mean(values)
        omitted = [{'omitted_seed': seed, 'remaining_workloads': len(seeds)-1,
                    'mean': mean(values[:i] + values[i+1:])}
                   for i, seed in enumerate(seeds)]
        for row in omitted:
            row['change_from_full_mean'] = row['mean'] - center
        strongest = max(omitted, key=lambda r: abs(r['change_from_full_mean']))
        result[metric] = {'full_workload_mean': center,
                          'leave_one_out_mean_range': [min(r['mean'] for r in omitted), max(r['mean'] for r in omitted)],
                          'largest_absolute_mean_change': abs(strongest['change_from_full_mean']),
                          'most_influential_seed': strongest['omitted_seed'],
                          'omissions': omitted}
    return {'schema_version': 1, 'synthetic': True, 'source_report_sha256': digest(report),
            'workload_units': len(seeds), 'selected_streams': streams[:], 'metrics': result,
            'limit': 'Descriptive leave-one-workload mean sensitivity, not a confidence interval, independent-stream estimate, convergence or draw-adequacy test. Ties use first configured workload.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    try:
        report, _ = run_study()
        if digest(report) != digest(json.loads((ROOT / 'stream_count_study_results.json').read_text())):
            raise ValueError('source study evidence differs')
        text = json.dumps(analyze(report), indent=2, allow_nan=False) + '\n'
        if args.check:
            if text != (ROOT / 'workload_influence_results.json').read_text():
                raise ValueError('saved influence evidence differs')
            print('Verified 30 leave-one-workload omissions per metric against regenerated 3240-scenario study; ranges are descriptive.')
        else:
            print(text, end='')
    except (ValueError, TypeError, KeyError, OSError, OverflowError) as error:
        raise SystemExit('Workload influence failed: ' + str(error))


if __name__ == '__main__':
    main()
