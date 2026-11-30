"""Optional chart renderer; install requirements-plot.txt before running."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent


def main():
    report = json.loads((ROOT / 'batch_results.json').read_text())
    rows = report['summary']
    means = [r['wait_minutes']['mean'] for r in rows]
    bounds = [r['wait_minutes']['bootstrap_percentile_95'] for r in rows]
    plt.rcParams['svg.hashsalt'] = 'maintenance-multiseed-v1'
    fig, ax = plt.subplots(figsize=(9, 4.6), layout='constrained')
    x = [r['technicians'] for r in rows]
    ax.bar(x, means, width=.55, color='#147d92')
    ax.errorbar(x, means, yerr=[[m - b[0] for m, b in zip(means, bounds)],
                              [b[1] - m for m, b in zip(means, bounds)]],
                fmt='none', color='#172b4d', capsize=7)
    for n, m, b in zip(x, means, bounds):
        ax.text(n, b[1] + 7, f'{m:.2f} [{b[0]:.2f}, {b[1]:.2f}]', ha='center', fontsize=10)
    ax.set(xticks=x, xlabel='Technicians sharing one FCFS queue',
           ylabel='Mean waiting time (minutes)', ylim=(0, 330),
           title='Synthetic repair queue: 30 workload seeds')
    ax.spines[['top', 'right']].set_visible(False)
    ax.grid(axis='y', alpha=.2)
    ax.set_axisbelow(True)
    fig.supxlabel('Bars: mean across seeds; whiskers: 95% percentile bootstrap interval for that mean.\n'
                  '40 jobs per 480-minute shift; 2,000 resamples. Not measured factory performance.', fontsize=9)
    fig.savefig(ROOT / 'batch_comparison.svg', metadata={'Date': None})
    fig.savefig('/tmp/maintenance-batch.png', dpi=140)
    plt.close(fig)


if __name__ == '__main__':
    main()
