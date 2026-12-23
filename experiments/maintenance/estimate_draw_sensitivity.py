"""Nested 5/10/20 noise-draw sensitivity with workload-level paired inference."""
import argparse
import copy
import json
from pathlib import Path
from statistics import mean
from batch import bootstrap_mean
from estimate_errors import METRICS
from estimate_replications import run_experiment
from policy_comparison import digest
from simulate import finite_number

ROOT=Path(__file__).resolve().parent


def build_sensitivity(sources):
    """Check shared configuration and exact scenario prefixes before averaging."""
    if len(sources)<2:raise ValueError('at least two source experiments required')
    indexed={}
    for source in sources:
        k=source['configuration']['error_replicates']
        if type(k) is not int or k<2 or k in indexed:raise ValueError('distinct integer replicate counts >=2 required')
        indexed[k]=source
    counts=sorted(indexed);largest=indexed[counts[-1]]
    config=copy.deepcopy(largest['configuration']);config.pop('error_replicates')
    seeds=config['seeds'];capacities=config['technicians'];amplitudes=config['amplitudes']
    source_rows={};scenario_counts=[]
    for k,source in sorted(indexed.items()):
        c=dict(source['configuration']);c.pop('error_replicates')
        if digest(c)!=digest(config):raise ValueError('source configuration drift')
        rows={r['seed']:r for r in source['runs']}
        if len(rows)!=len(source['runs']) or set(rows)!=set(seeds):raise ValueError('workload coverage drift')
        source_rows[k]=rows
        scenario_counts.append({'replicates':k,'scenario_count':sum(len(r['scenarios']) for r in rows.values()),'source_sha256':digest(source)})
    runs=[]
    for seed in seeds:
        reference=source_rows[counts[-1]][seed]
        largest_cases={(s['amplitude'],s['replicate'],s['technicians']):s for s in reference['scenarios']}
        means=[]
        for k in counts:
            row=source_rows[k][seed]
            if row['workload_sha256']!=reference['workload_sha256']:raise ValueError('workload hash drift')
            cases={(s['amplitude'],s['replicate'],s['technicians']):s for s in row['scenarios']}
            expected={(0,None,n) for n in capacities}|{(a,r,n) for a in amplitudes for r in range(k) for n in capacities}
            if len(cases)!=len(row['scenarios']) or set(cases)!=expected:raise ValueError('scenario prefix coverage drift')
            changes=[]
            for key,s in cases.items():
                if key not in largest_cases or digest(s)!=digest(largest_cases[key]):raise ValueError('scenario prefix content drift')
                control=cases[(0,None,s['technicians'])]
                if s['actual_repair_minutes']!=control['actual_repair_minutes']:raise ValueError('actual repair total drift')
                if any(not finite_number(s[m]) for m in METRICS):raise ValueError('finite source metrics required')
            for a in amplitudes:
                for n in capacities:
                    control=cases[(0,None,n)]
                    changes.append({'amplitude':a,'technicians':n,'metrics':{
                        m:mean(cases[(a,r,n)][m]-control[m] for r in range(k)) for m in METRICS}})
            if digest(changes)!=digest(row['replicate_mean_paired_changes']):raise ValueError('source average arithmetic drift')
            means.append({'replicates':k,'paired_changes':changes})
        runs.append({'seed':seed,'workload_sha256':reference['workload_sha256'],'count_means':means})
    summaries=[];contrasts=[]
    for i,k in enumerate(counts):
        group=[]
        for j,(a,n) in enumerate((a,n) for a in amplitudes for n in capacities):
            values=lambda metric:[r['count_means'][i]['paired_changes'][j]['metrics'][metric] for r in runs]
            group.append({'amplitude':a,'technicians':n,'workload_count':len(seeds),'metrics':{
                m:bootstrap_mean(values(m),config['bootstrap_resamples'],config['bootstrap_seed']) for m in METRICS}})
            if i:
                contrasts.append({'baseline_replicates':counts[0],'comparison_replicates':k,'amplitude':a,'technicians':n,
                    'workload_count':len(seeds),'metrics':{m:bootstrap_mean([
                        r['count_means'][i]['paired_changes'][j]['metrics'][m]-r['count_means'][0]['paired_changes'][j]['metrics'][m]
                        for r in runs],config['bootstrap_resamples'],config['bootstrap_seed']) for m in METRICS}})
        if digest(group)!=digest(indexed[k]['summary']):raise ValueError('source bootstrap summary drift')
        summaries.append({'replicates':k,'groups':group})
    config.update(replicate_counts=counts,baseline_replicates=counts[0],
        comparison='nested noise prefixes; paired difference of finite-draw means within workload, then pointwise bootstrap across workload seeds; no convergence or hierarchical guarantee')
    return {'schema_version':1,'synthetic':True,'configuration':config,'source_experiments':scenario_counts,
            'total_scheduled_scenarios':sum(r['scenario_count'] for r in scenario_counts),'summary':summaries,
            'paired_count_contrasts':contrasts,'runs':runs}


def run_sensitivity(counts=(5,10,20),seeds=range(30),technicians=(1,2,3),amplitudes=(.25,.5),resamples=2000):
    counts=list(counts)
    if len(counts)<2 or any(type(k) is not int or k<2 for k in counts) or len(set(counts))!=len(counts):
        raise ValueError('at least two distinct plain integer draw counts >=2 required')
    seeds,technicians,amplitudes=list(seeds),list(technicians),list(amplitudes)
    sources=[run_experiment(seeds,technicians,k,amplitudes,resamples) for k in sorted(counts)]
    return build_sensitivity(sources),sources


def main():
    parser=argparse.ArgumentParser(description=__doc__);mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--check',action='store_true');mode.add_argument('--trace',action='store_true');args=parser.parse_args()
    report,sources=run_sensitivity()
    if digest(sources[0])!=digest(json.loads((ROOT/'estimate_replication_results.json').read_text())):
        raise ValueError('historical five-draw evidence differs; no success output')
    text=json.dumps(report,indent=2,allow_nan=False)+'\n'
    if args.check:
        if text!=(ROOT/'estimate_draw_sensitivity_results.json').read_text():raise ValueError('saved draw-sensitivity evidence differs; no file replaced')
        print('Verified 6570 scheduled scenarios, nested draw prefixes and 30 workload inference units; saved evidence unchanged.')
    elif args.trace:print(json.dumps({'analysis':report,'source_experiments':sources},indent=2,allow_nan=False))
    else:print(text,end='')


if __name__=='__main__':main()
