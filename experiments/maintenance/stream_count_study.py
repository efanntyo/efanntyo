"""Finite named-stream/count sensitivity; workload-level conditional inference."""
import argparse
import copy
import json
from pathlib import Path
from statistics import mean
from batch import bootstrap_mean
from estimate_draw_sensitivity import build_sensitivity
from estimate_errors import METRICS
from estimate_replications import run_experiment
from policy_comparison import digest

ROOT = Path(__file__).resolve().parent


def build_study(sources):
    if len(sources) < 2:
        raise ValueError('at least two named streams required')
    indexed = {}
    for group in sources:
        if len(group) != 2:
            raise ValueError('exactly two draw counts required per stream')
        stream = group[0]['configuration'].get('noise_stream')
        if type(stream) is not int or stream < 0 or stream in indexed:
            raise ValueError('distinct explicit nonnegative integer streams required')
        analysis = build_sensitivity(group)
        indexed[stream] = (analysis, group)
    streams = sorted(indexed)
    config = copy.deepcopy(indexed[streams[0]][0]['configuration'])
    config.pop('noise_stream')
    counts = config['replicate_counts']
    seeds = config['seeds']
    if len(config['technicians']) != 1 or len(config['amplitudes']) != 1:
        raise ValueError('this bounded study requires one capacity and amplitude')
    workload_reference = {}
    source_evidence = []
    for stream in streams:
        analysis, group = indexed[stream]
        candidate = dict(analysis['configuration'])
        candidate.pop('noise_stream')
        if digest(candidate) != digest(config):
            raise ValueError('cross-stream configuration drift')
        largest = max(group, key=lambda r: r['configuration']['error_replicates'])
        for row in largest['runs']:
            controls = [s for s in row['scenarios'] if s['amplitude'] == 0]
            identity = digest([row['workload_sha256'], controls])
            if stream == streams[0]:
                workload_reference[row['seed']] = identity
            elif workload_reference.get(row['seed']) != identity:
                raise ValueError('cross-stream workload or perfect-control drift')
        source_evidence.append({'stream': stream, 'analysis_sha256': digest(analysis),
                                'experiments': analysis['source_experiments']})
    workloads = []
    for seed in seeds:
        changes = []
        for stream in streams:
            row = next(r for r in indexed[stream][0]['runs'] if r['seed'] == seed)
            low, high = [r['paired_changes'][0]['metrics'] for r in row['count_means']]
            changes.append({'stream': stream, 'metrics': {m: high[m] - low[m] for m in METRICS}})
        workloads.append({'seed': seed, 'stream_count_changes': changes,
                          'mean_across_selected_streams': {m: mean(r['metrics'][m] for r in changes) for m in METRICS}})
    per_stream = [{'stream': stream, 'paired_count_contrast': indexed[stream][0]['paired_count_contrasts'][0]}
                  for stream in streams]
    summary = {m: bootstrap_mean([r['mean_across_selected_streams'][m] for r in workloads],
                                config['bootstrap_resamples'], config['bootstrap_seed']) for m in METRICS}
    ranges = {m: [min(r['paired_count_contrast']['metrics'][m]['mean'] for r in per_stream),
                  max(r['paired_count_contrast']['metrics'][m]['mean'] for r in per_stream)] for m in METRICS}
    total = sum(s['scenario_count'] for r in source_evidence for s in r['experiments'])
    distinct = len(seeds) * (1 + len(streams) * counts[-1])
    config.update(streams=streams, comparison='higher minus lower draw-count mean within stream/workload; average selected streams within workload; pointwise bootstrap across workloads only')
    return {'schema_version': 1, 'synthetic': True, 'configuration': config,
            'total_scheduled_scenarios': total, 'distinct_scheduled_configurations': distinct,
            'workload_inference_units': len(seeds), 'source_evidence': source_evidence,
            'per_stream': per_stream, 'selected_stream_mean_count_change': summary,
            'descriptive_range_of_stream_means': ranges, 'workloads': workloads,
            'limit': 'Finite selected pseudorandom streams; range is not an interval. No independence, convergence, equivalence, draw-adequacy or hierarchical-uncertainty guarantee.'}


def run_study(streams=(0, 1, 2, 3), counts=(5, 20), seeds=range(30), resamples=2000):
    streams, counts, seeds = list(streams), list(counts), list(seeds)
    if (len(streams) < 2 or any(type(s) is not int or s < 0 for s in streams)
            or len(set(streams)) != len(streams) or len(counts) != 2
            or any(type(k) is not int or k < 2 for k in counts) or len(set(counts)) != 2):
        raise ValueError('distinct nonnegative streams and exactly two distinct integer counts >=2 required')
    sources = [[run_experiment(seeds, (2,), k, (.5,), resamples, noise_stream=s)
                for k in sorted(counts)] for s in sorted(streams)]
    return build_study(sources), sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--trace', action='store_true')
    args = parser.parse_args()
    try:
        report, sources = run_study()
        legacy = json.loads((ROOT / 'estimate_replication_results.json').read_text())
        if digest(run_experiment()) != digest(legacy):
            raise ValueError('historical replication evidence differs')
        text = json.dumps(report, indent=2, allow_nan=False) + '\n'
        if args.check:
            if text != (ROOT / 'stream_count_study_results.json').read_text():
                raise ValueError('saved stream/count evidence differs')
            print('Verified 3240 study scenarios, 2430 distinct configurations, 30 workload inference units and historical 990-scenario control.')
        elif args.trace:
            print(json.dumps({'analysis': report, 'source_experiments': sources}, indent=2, allow_nan=False))
        else:
            print(text, end='')
    except (ValueError, TypeError, KeyError, OSError) as error:
        raise SystemExit('Stream/count study failed: ' + str(error))


if __name__ == '__main__':
    main()
