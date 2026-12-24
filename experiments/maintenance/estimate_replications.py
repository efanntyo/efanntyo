"""Paired severity sweep with workload-level, not replicate-level, inference."""
import argparse
import json
import random
from statistics import mean
from aging_policy import schedule_aging
from batch import bootstrap_mean
from estimate_errors import METRICS
from policy_comparison import digest
from simulate import events


def validate_noise_stream(noise_stream):
    if noise_stream is not None and (type(noise_stream) is not int or noise_stream < 0):
        raise ValueError('noise_stream must be None or a nonnegative plain integer')


def estimates_for(jobs, seed, replicate, amplitude, *, noise_stream=None):
    validate_noise_stream(noise_stream)
    if (type(seed) is not int or type(replicate) is not int or replicate < 0
            or type(amplitude) not in (int, float) or not 0 <= amplitude < 1):
        raise ValueError('integer seed/nonnegative replicate and finite amplitude in [0,1) required')
    key = f'maintenance-estimate-severity-v1:{seed}:{replicate}'
    if noise_stream is not None:
        key += f':stream:{noise_stream}'
    rng = random.Random(key)
    return [duration * (1 + amplitude * rng.choice((-1, 1))) for _, duration in jobs]


def run_experiment(seeds=range(30), technicians=(1, 2, 3), replicates=5,
                   amplitudes=(0.25, 0.5), resamples=2000, *, noise_stream=None):
    validate_noise_stream(noise_stream)
    seeds, technicians, amplitudes = list(seeds), list(technicians), list(amplitudes)
    if (len(seeds)<2 or any(type(s) is not int for s in seeds) or len(set(seeds))!=len(seeds)
            or not technicians or any(type(n) is not int or n<1 for n in technicians)
            or len(set(technicians))!=len(technicians)
            or type(replicates) is not int or replicates<2
            or not amplitudes or any(type(a) not in (int,float) or not 0<a<1 for a in amplitudes)
            or len(set(amplitudes))!=len(amplitudes)
            or type(resamples) is not int or resamples<100):
        raise ValueError('distinct valid workload/capacity/amplitude settings and at least two error replicates required')
    seeds, technicians, amplitudes=sorted(seeds),sorted(technicians),sorted(amplitudes)
    runs=[]
    for seed in seeds:
        jobs=events(seed); scenarios=[]; controls={}
        def scenario(estimates,n,amplitude,replicate):
            result=schedule_aging(jobs,n,threshold=60,estimates=estimates)
            trace=result['trace']
            if sorted(r['job_id'] for r in trace)!=list(range(len(jobs))):raise ValueError('job coverage changed')
            if any(r['duration']!=jobs[r['job_id']][1] or r['end']!=r['start']+r['duration'] for r in trace):
                raise ValueError('actual duration changed')
            return {'amplitude':amplitude,'replicate':replicate,'technicians':n,
                    'estimates_sha256':digest(estimates),'trace_sha256':digest(trace),
                    'actual_repair_minutes':sum(r['duration'] for r in trace),
                    **{m:result['metrics'][m] for m in METRICS}}
        for n in technicians:
            controls[n]=scenario([d for _,d in jobs],n,0,None);scenarios.append(controls[n])
        for amplitude in amplitudes:
            for replicate in range(replicates):
                estimates=estimates_for(jobs,seed,replicate,amplitude,noise_stream=noise_stream)
                for n in technicians:scenarios.append(scenario(estimates,n,amplitude,replicate))
        averaged=[]
        for amplitude in amplitudes:
            for n in technicians:
                selected=[s for s in scenarios if s['amplitude']==amplitude and s['technicians']==n]
                if any(s[m] is None for s in selected+[controls[n]] for m in METRICS):
                    raise ValueError('undefined long-job metric')
                averaged.append({'amplitude':amplitude,'technicians':n,'metrics':{
                    m:mean(s[m]-controls[n][m] for s in selected) for m in METRICS}})
        runs.append({'seed':seed,'workload_sha256':digest(jobs),'scenarios':scenarios,
                     'replicate_mean_paired_changes':averaged})
    summary=[]
    for amplitude in amplitudes:
        for n in technicians:
            selected=[next(s for s in r['replicate_mean_paired_changes']
                           if s['amplitude']==amplitude and s['technicians']==n) for r in runs]
            summary.append({'amplitude':amplitude,'technicians':n,'workload_count':len(seeds),
                            'metrics':{m:bootstrap_mean([s['metrics'][m] for s in selected],resamples) for m in METRICS}})
    report = {'schema_version':1,'synthetic':True,'configuration':{
        'seeds':seeds,'technicians':technicians,'amplitudes':amplitudes,'error_replicates':replicates,
        'jobs_per_seed':40,'horizon_minutes':480,'threshold_minutes':60,
        'bootstrap_resamples':resamples,'bootstrap_seed':20261130,
        'rng_protocol':'Random string maintenance-estimate-severity-v1:seed:replicate; shared signs across amplitudes/capacities',
        'comparison':'replicate-mean paired change versus perfect per workload, then pointwise percentile bootstrap across workload seeds; finite error average, not nested bootstrap or individual bounds'},
        'summary':summary,'runs':runs}
    if noise_stream is not None:
        report['configuration']['noise_stream'] = noise_stream
        report['configuration']['rng_protocol'] = (
            'Random string maintenance-estimate-severity-v1:seed:replicate:stream:noise_stream; '
            'shared signs across amplitudes/capacities')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--noise-stream', type=int, default=None,
                        help='nonnegative error-stream selector; omitted preserves legacy draws')
    args = parser.parse_args()
    try:
        report = run_experiment(noise_stream=args.noise_stream)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(report,indent=2,allow_nan=False))


if __name__=='__main__':main()
