"""Render verified seed-0 policy timelines; requires optional pinned Matplotlib."""
import argparse
from io import BytesIO
from pathlib import Path
from demo_policy_trace import inspect
from policy_comparison import POLICIES

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / 'policy_trace_comparison.svg'


def chart_data():
    """Regenerate schedules and check saved workload/trace hashes before plotting."""
    result = inspect(seed=0, technicians=2)
    highlight = result['most_delayed_job']['job_id']
    return {'seed': result['seed'], 'technicians': result['technicians'],
            'horizon': 480, 'highlight_job': highlight,
            'x_limit': max(row['end'] for rows in result['raw_traces'].values() for row in rows) + 30,
            'panels': [{'policy': policy, 'metrics': result['per_policy_metrics'][policy],
                        'bars': [{'job_id': r['job_id'], 'technician': r['technician'],
                                  'arrival': r['arrival'], 'start': r['start'], 'end': r['end'],
                                  'width': r['duration'], 'wait': r['wait'],
                                  'long_job': r['duration'] > 25, 'highlight': r['job_id'] == highlight}
                                 for r in result['raw_traces'][policy]]} for policy in POLICIES]}


def render(data, preview=None):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    with plt.rc_context({'svg.hashsalt': 'maintenance-policy-timeline-v1', 'svg.fonttype': 'none',
                         'font.family': 'DejaVu Sans', 'font.size': 10}):
        fig, axes = plt.subplots(2, 1, figsize=(12, 5.8), sharex=True)
        try:
            for ax, panel in zip(axes, data['panels']):
                selected = next(r for r in panel['bars'] if r['highlight'])
                for row in panel['bars']:
                    color = '#b54708' if row['highlight'] else '#1d6084' if row['long_job'] else '#91bdcf'
                    ax.broken_barh([(row['start'], row['width'])], (row['technician'] - .26, .52),
                                   facecolors=color, edgecolors='white', linewidth=.5)
                y = selected['technician'] + .36
                ax.plot([selected['arrival'], selected['start']], [y, y], color='#b54708', linestyle='--', linewidth=1.8)
                ax.scatter([selected['arrival']], [y], color='#b54708', marker='|', s=100)
                ax.text((selected['arrival'] + selected['start']) / 2, y + .11,
                        f"Job {selected['job_id']} wait: {selected['wait']:.2f} min", ha='center', fontsize=9, color='#853500')
                ax.text(selected['start'] + selected['width'] / 2, selected['technician'],
                        str(selected['job_id']), color='white', ha='center', va='center', fontsize=9)
                metrics = panel['metrics']
                label = 'FCFS' if panel['policy'] == 'fcfs' else 'Shortest available repair'
                ax.set_title(f"{label} | mean wait {metrics['mean_wait_minutes_all_arrivals']:.2f} min | "
                             f"completed in shift {metrics['completed_in_shift']}/40", loc='left', fontsize=11)
                ax.axvline(data['horizon'], color='#555555', linestyle=':', linewidth=1.5)
                ax.set(yticks=[0, 1], yticklabels=['Technician 1', 'Technician 2'],
                       ylim=(-.55, 1.95), xlim=(0, data['x_limit']))
                ax.grid(axis='x', alpha=.2)
                ax.spines[['top', 'right']].set_visible(False)
            axes[-1].set_xlabel('Minutes since shift start (same scale; service after 480 minutes remains visible)')
            fig.suptitle('Synthetic maintenance: identical 40 jobs, seed 0, two technicians', fontsize=13, y=.98)
            fig.legend(handles=[Patch(facecolor='#91bdcf', label='Repair at most 25 min'),
                                Patch(facecolor='#1d6084', label='Repair over 25 min'),
                                Patch(facecolor='#b54708', label='Job 16 service'),
                                Line2D([0], [0], color='#b54708', linestyle='--', label='Job 16 waiting'),
                                Line2D([0], [0], color='#555555', linestyle=':', label='480-minute shift end')],
                       loc='lower center', ncol=3, frameon=False, bbox_to_anchor=(.5, .045), fontsize=9)
            fig.text(.5, .015, 'Exact durations assumed known; no preemption. One fixed seed is explanatory, not an uncertainty estimate or staffing recommendation.',
                     ha='center', fontsize=8)
            fig.subplots_adjust(top=.86, bottom=.25, left=.105, right=.98, hspace=.6)
            buffer = BytesIO()
            fig.savefig(buffer, format='svg', metadata={'Date': None})
            if preview is not None:
                fig.savefig(preview, dpi=140)
            return buffer.getvalue()
        finally:
            plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='compare regenerated SVG with committed bytes; write nothing')
    parser.add_argument('--preview', type=Path, help='optional PNG for visual inspection (not used by --check)')
    args = parser.parse_args()
    try:
        if args.check and args.preview:
            raise ValueError('--check and --preview cannot be combined')
        output = render(chart_data(), args.preview)
        if args.check:
            if output != TARGET.read_bytes():
                raise ValueError('regenerated SVG differs from committed chart')
        else:
            TARGET.write_bytes(output)
    except (ValueError, OSError) as error:
        raise SystemExit(f'Policy chart failed: {error}') from error
    print('PASS: verified workload/traces; ' + ('SVG matches committed bytes' if args.check else 'SVG regenerated'))


if __name__ == '__main__':
    main()
