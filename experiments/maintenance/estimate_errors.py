"""Paired synthetic estimate-error study; no learned or operational forecasts."""
import json
import random
from aging_policy import schedule_aging
from batch import bootstrap_mean
from policy_comparison import digest
from simulate import events

METRICS = ('mean_wait_minutes_all_arrivals', 'max_wait_minutes', 'long_job_mean_wait_minutes')
MODELS = ('perfect', 'common_double', 'binary_noise')


def estimates_for(jobs, seed, model):
    if type(seed) is not int or model not in MODELS:
        raise ValueError('integer seed and known estimate model required')
    rng = random.Random(seed + 20261215)
    factors = [1 if model == 'perfect' else 2 if model == 'common_double'
               else rng.choice((0.5, 1.5)) for _ in jobs]
    return [d * f for (_, d), f in zip(jobs, factors)]


def run_experiment(seeds=range(30), technicians=(1, 2, 3), resamples=2000):
    seeds, technicians = list(seeds), list(technicians)
    if (len(seeds) < 2 or any(type(s) is not int for s in seeds)
            or len(set(seeds)) != len(seeds)):
        raise ValueError('at least two distinct integer seeds required')
    if (not technicians or any(type(n) is not int or n < 1 for n in technicians)
            or len(set(technicians)) != len(technicians)):
        raise ValueError('distinct positive integer technician counts required')
    if type(resamples) is not int or resamples < 100:
        raise ValueError('at least 100 bootstrap resamples required')
    seeds, technicians = sorted(seeds), sorted(technicians)
    runs = []
    for seed in seeds:
        jobs = events(seed)
        scenarios = []
        for model in MODELS:
            estimates = estimates_for(jobs, seed, model)
            for n in technicians:
                result = schedule_aging(jobs, n, threshold=60, estimates=estimates)
                trace = result['trace']
                # Independently check physical work is unchanged in every scenario.
                if sorted(r['job_id'] for r in trace) != list(range(len(jobs))):
                    raise ValueError('job coverage changed')
                if any(r['duration'] != jobs[r['job_id']][1] or r['end'] != r['start'] + r['duration'] for r in trace):
                    raise ValueError('actual duration changed')
                scenarios.append({'model': model, 'technicians': n,
                                  'estimates_sha256': digest(estimates),
                                  'trace_sha256': digest(trace),
                                  'actual_repair_minutes': sum(r['duration'] for r in trace),
                                  **{m:result['metrics'][m] for m in METRICS}})
        runs.append({'seed':seed, 'workload_sha256':digest(jobs), 'scenarios':scenarios})
    changes = []
    for model in MODELS[1:]:
        for n in technicians:
            deltas = {m:[] for m in METRICS}
            for row in runs:
                base = next(s for s in row['scenarios'] if s['model']=='perfect' and s['technicians']==n)
                case = next(s for s in row['scenarios'] if s['model']==model and s['technicians']==n)
                for m in METRICS:
                    if base[m] is None or case[m] is None:
                        raise ValueError('long-job statistic undefined for workload')
                    deltas[m].append(case[m]-base[m])
            changes.append({'model':model,'technicians':n,'metrics':{
                m:bootstrap_mean(deltas[m],resamples) for m in METRICS}})
    return {'schema_version':1,'synthetic':True,
            'configuration':{'seeds':seeds,'technicians':technicians,'models':list(MODELS),
                'threshold_minutes':60,'jobs_per_seed':40,'horizon_minutes':480,
                'error_seed_offset':20261215,'bootstrap_seed':20261130,'bootstrap_resamples':resamples,
                'comparison':'model minus perfect on paired workload seeds; pointwise percentile 95% intervals, not simultaneous or individual bounds'},
            'paired_changes':changes,'runs':runs}


if __name__=='__main__':
    print(json.dumps(run_experiment(),indent=2,allow_nan=False))
