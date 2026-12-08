"""Optional Matplotlib chart, read from the committed arrival-pattern JSON."""
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
r = json.loads((ROOT / 'arrival_sensitivity_results.json').read_text())
plt.rcParams['svg.hashsalt'] = 'maintenance-arrival-pattern-v1'
fig, axes = plt.subplots(1, 3, figsize=(11, 4.6), layout='constrained')
models = ['uniform', 'regular', 'two_bursts']
for n, ax in zip((1, 2, 3), axes):
    rows = [next(row for row in r['summary'] if row['model'] == model and row['technicians'] == n)
            for model in models]
    means = [row['wait_minutes']['mean'] for row in rows]
    bounds = [row['wait_minutes']['bootstrap_percentile_95'] for row in rows]
    ax.errorbar(range(3), means, yerr=[[m-b[0] for m, b in zip(means, bounds)],
                                     [b[1]-m for m, b in zip(means, bounds)]],
                fmt='o', capsize=6, color='#147d92')
    ax.set(title=f'{n} technician' + ('s' if n > 1 else ''), ylabel='Mean wait (minutes)',
           xticks=range(3), xticklabels=['Uniform', 'Regular', 'Two bursts'])
    ax.set_ylim(bottom=0)
    ax.set_xlim(-.5, 2.5)
    ax.spines[['top', 'right']].set_visible(False)
    ax.grid(axis='y', alpha=.2)
fig.suptitle('Arrival-pattern sensitivity: identical repair work, 30 paired seeds')
fig.supxlabel('Pointwise 95% bootstrap intervals; separate y-axis scales. 40 jobs per seed; identical duration sequence across arrival models.\n'
              'Realized arrival means differ; timing pattern and spacing change together. Synthetic assumptions, not a staffing recommendation.', fontsize=9)
fig.savefig(ROOT / 'arrival_sensitivity_comparison.svg', metadata={'Date': None})
fig.savefig('/tmp/arrival-sensitivity8.png', dpi=130)
plt.close(fig)
