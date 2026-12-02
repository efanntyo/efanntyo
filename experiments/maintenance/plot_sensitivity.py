"""Optional Matplotlib view of the committed workload-sensitivity results."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent


def main():
    report = json.loads((ROOT / 'sensitivity_results.json').read_text())
    plt.rcParams['svg.hashsalt'] = 'maintenance-job-count-sensitivity-v1'
    fig, ax = plt.subplots(figsize=(9, 5.2), layout='constrained')
    colors = ['#147d92', '#c66716', '#329056']
    for n, color in zip(report['configuration']['technicians'], colors):
        rows = [r for r in report['summary'] if r['technicians'] == n]
        counts = [r['job_count'] for r in rows]
        means = [r['wait_minutes']['mean'] for r in rows]
        bounds = [r['wait_minutes']['bootstrap_percentile_95'] for r in rows]
        ax.plot(counts, means, marker='o', color=color, label=f'{n} technician' + ('s' if n != 1 else ''))
        ax.fill_between(counts, [b[0] for b in bounds], [b[1] for b in bounds], color=color, alpha=.15)
    ax.set(xlabel='Synthetic jobs admitted per 480-minute shift', ylabel='Mean waiting time (minutes)',
           title='Workload sensitivity: same 30 seeds at each load',
           xticks=report['configuration']['job_counts'])
    ax.set_ylim(bottom=0, top=580)
    ax.spines[['top', 'right']].set_visible(False)
    ax.grid(alpha=.2)
    ax.legend(loc='upper left')
    fig.supxlabel('Shading: 95% bootstrap interval for the seed-level mean; 2,000 resamples.\n'
                  'Uniform arrivals and 10–40 minute repairs. Synthetic model, not a factory staffing recommendation.', fontsize=9)
    fig.savefig(ROOT / 'sensitivity_comparison.svg', metadata={'Date': None})
    fig.savefig('/tmp/maintenance-sensitivity.png', dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    main()
