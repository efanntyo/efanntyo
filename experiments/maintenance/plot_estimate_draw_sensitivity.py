"""Regenerate nested-draw evidence before plotting all paired count contrasts."""
import argparse
from io import BytesIO
import json
from pathlib import Path
from estimate_draw_sensitivity import run_sensitivity
from policy_comparison import digest

ROOT=Path(__file__).resolve().parent
TARGET=ROOT/'estimate_draw_sensitivity.svg'
METRICS=[('mean_wait_minutes_all_arrivals','Mean wait: all arrivals'),
         ('max_wait_minutes','Maximum wait'),
         ('long_job_mean_wait_minutes','Mean wait: repairs over 25 min')]


def chart_data():
    report,sources=run_sensitivity()
    if digest(sources[0])!=digest(json.loads((ROOT/'estimate_replication_results.json').read_text())):
        raise ValueError('historical five-draw evidence differs')
    if digest(report)!=digest(json.loads((ROOT/'estimate_draw_sensitivity_results.json').read_text())):
        raise ValueError('complete draw-sensitivity evidence differs')
    expected={'replicate_counts':[5,10,20],'seeds':list(range(30)),'technicians':[1,2,3],
              'amplitudes':[.25,.5],'jobs_per_seed':40,'horizon_minutes':480,
              'threshold_minutes':60,'bootstrap_resamples':2000,'bootstrap_seed':20261130}
    if any(digest(report['configuration'][k])!=digest(v) for k,v in expected.items()):
        raise ValueError('chart requires the documented default protocol')
    return report['paired_count_contrasts']


def render(rows,preview=None):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    with plt.rc_context({'svg.hashsalt':'maintenance-draw-sensitivity-v1','svg.fonttype':'none',
                         'font.family':'DejaVu Sans','font.size':9}):
        fig,axes=plt.subplots(3,3,figsize=(15,11),sharey=True)
        try:
            for column,n in enumerate((1,2,3)):
                selected=[r for r in rows if r['technicians']==n]
                for row,(metric,title) in enumerate(METRICS):
                    ax=axes[row,column]
                    for y,item in enumerate(selected):
                        stat=item['metrics'][metric];value=stat['mean'];lo,hi=stat['bootstrap_percentile_95']
                        color='#1d6084' if item['comparison_replicates']==10 else '#b54708'
                        ax.hlines(y,lo,hi,color=color,linewidth=1.6)
                        ax.vlines([lo,hi],y-.08,y+.08,color=color,linewidth=1.6)
                        ax.plot(value,y,marker='o' if item['amplitude']==.25 else 's',color=color,markersize=5)
                        ax.annotate(f'{value:+.4f}',(value,y),xytext=(0,10),textcoords='offset points',ha='center',fontsize=8)
                    ax.axvline(0,color='#555555',linestyle='--',linewidth=1)
                    ax.set_title(f'{n} technician'+('s' if n!=1 else '')+' | '+title,fontsize=10)
                    ax.set(yticks=range(4),yticklabels=[f"{r['comparison_replicates']}−5 draws | ±{int(100*r['amplitude'])}%" for r in selected],ylim=(3.65,-.7))
                    ax.set_xlabel('Paired change versus 5 draws (minutes)',fontsize=9)
                    ax.grid(axis='x',alpha=.2);ax.margins(x=.25);ax.spines[['top','right']].set_visible(False)
                    if all(r['metrics'][metric]['mean']==0 and all(v==0 for v in r['metrics'][metric]['bootstrap_percentile_95']) for r in selected):
                        ax.set_xlim(-.05,.05)
                        ax.text(.02,.96,'All reported zero',transform=ax.transAxes,ha='left',va='top',fontsize=8)
            fig.suptitle('Synthetic maintenance: nested noise-draw sensitivity\n10/20 minus 5 draws within the same 30 workloads; 60-minute aging override',fontsize=15,y=.98)
            fig.text(.5,.065,'Points: workload-mean paired differences; whiskers: pointwise 95% bootstrap across 30 workloads, 2,000 resamples. Panel scales differ. Maxima are per-workload.',ha='center',fontsize=9)
            fig.text(.5,.04,'6,570 scheduled scenarios repeat prefixes (3,690 distinct configurations); only 30 inference units. Rows are correlated.',ha='center',fontsize=9)
            fig.text(.5,.015,'Not convergence, equivalence, individual-job bounds, simultaneous bands or an operational forecast.',ha='center',fontsize=9)
            fig.subplots_adjust(top=.89,bottom=.13,left=.16,right=.985,wspace=.32,hspace=.55)
            out=BytesIO();fig.savefig(out,format='svg',metadata={'Date':None})
            if preview is not None:fig.savefig(preview,dpi=130)
            return out.getvalue()
        finally:plt.close(fig)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true');parser.add_argument('--preview',type=Path)
    args=parser.parse_args()
    try:
        if args.check and args.preview:raise ValueError('--check and --preview cannot be combined')
        result=render(chart_data(),args.preview)
        if args.check:
            if result!=TARGET.read_bytes():raise ValueError('regenerated SVG differs from committed chart')
        else:TARGET.write_bytes(result)
    except (ValueError,OSError) as error:
        raise SystemExit(f'Draw-sensitivity chart failed: {error}') from error
    print('PASS: complete 6570-scenario draw-count evidence and five-draw history verified; '+('SVG matches committed bytes' if args.check else 'SVG regenerated'))


if __name__=='__main__':main()
