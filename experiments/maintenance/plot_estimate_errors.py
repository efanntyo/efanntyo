"""Render verified two-technician estimate-error trade-offs with pointwise intervals."""
import argparse
from io import BytesIO
import json
from pathlib import Path
from demo_estimate_errors import verify
from estimate_errors import run_experiment

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / 'estimate_error_comparison.svg'
METRICS = [('mean_wait_minutes_all_arrivals', 'Mean wait: all arrivals'),
           ('max_wait_minutes', 'Maximum wait: per-seed maximum'),
           ('long_job_mean_wait_minutes', 'Mean wait: repairs over 25 min')]


def chart_data():
    report = run_experiment()
    verify(report, json.loads((ROOT / 'estimate_error_results.json').read_text()))
    return [row for row in report['paired_changes'] if row['technicians'] == 2]


def render(rows, preview=None):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    with plt.rc_context({'svg.hashsalt': 'maintenance-estimate-error-v1', 'svg.fonttype': 'none',
                         'font.family': 'DejaVu Sans', 'font.size': 10}):
        fig, axes = plt.subplots(1, 3, figsize=(12, 4.6), sharey=True)
        try:
            for ax, (metric, title) in zip(axes, METRICS):
                for y, row in enumerate(rows):
                    item = row['metrics'][metric]
                    value = item['mean']
                    lower, upper = item['bootstrap_percentile_95']
                    ax.errorbar(value, y, xerr=[[value - lower], [upper - value]], fmt='o',
                                capsize=5, color=('#1d6084', '#b54708')[y], markersize=7)
                    ax.annotate(f'{value:+.2f}', (value, y), xytext=(0, 12),
                                textcoords='offset points', ha='center', fontsize=10)
                ax.axvline(0, color='#555555', linestyle='--', linewidth=1)
                ax.set_title(title, fontsize=11)
                ax.set_xlabel('Change versus perfect estimates (min)')
                ax.set(yticks=range(len(rows)),
                       yticklabels=[{'common_double': 'Common scale: 2 x actual', 'binary_noise': 'Binary noise: 0.5 / 1.5 x'}[r['model']] for r in rows],
                       ylim=(1.65, -.65))
                ax.grid(axis='x', alpha=.2)
                ax.margins(x=.3)
                ax.spines[['top', 'right']].set_visible(False)
            fig.suptitle('Synthetic maintenance: duration-estimate errors\nTwo technicians; same 30 paired workloads; 60-min aging override', fontsize=14, y=.98)
            fig.text(.5, .07, 'Points: mean paired differences; whiskers: pointwise 95% percentile bootstrap, 2,000 resamples. Panels use different scales.',
                     ha='center', fontsize=9)
            fig.text(.5, .025, 'Synthetic corruption of actual durations; one noise draw per job. No forecast-quality or staffing claim.',
                     ha='center', fontsize=9)
            fig.subplots_adjust(top=.73, bottom=.25, left=.19, right=.98, wspace=.4)
            buffer = BytesIO()
            fig.savefig(buffer, format='svg', metadata={'Date': None})
            if preview is not None:
                fig.savefig(preview, dpi=140)
            return buffer.getvalue()
        finally:
            plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='compare SVG bytes; write nothing')
    parser.add_argument('--preview', type=Path, help='optional PNG for visual inspection')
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
        raise SystemExit(f'Estimate-error chart failed: {error}') from error
    print('PASS: full estimate-error evidence verified; ' + ('SVG matches committed bytes' if args.check else 'SVG regenerated'))


if __name__ == '__main__':
    main()
