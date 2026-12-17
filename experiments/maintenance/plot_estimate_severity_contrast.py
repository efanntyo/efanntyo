"""Render verified direct estimate-severity contrasts across capacities with pointwise intervals."""
import argparse
from io import BytesIO
import json
from pathlib import Path
from demo_estimate_replications import verify as verify_source
from demo_estimate_severity_contrast import verify
from estimate_replications import run_experiment
from estimate_severity_contrast import build_contrast

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / 'estimate_severity_contrast.svg'
METRICS = [('mean_wait_minutes_all_arrivals', 'Mean wait: all arrivals'),
           ('max_wait_minutes', 'Maximum wait: per-seed maximum'),
           ('long_job_mean_wait_minutes', 'Mean wait: repairs over 25 min')]


def chart_data():
    source = run_experiment()
    verify_source(source, json.loads((ROOT / 'estimate_replication_results.json').read_text()),
                  json.loads((ROOT / 'estimate_error_results.json').read_text()))
    report = build_contrast(source)
    verify(report, json.loads((ROOT / 'estimate_severity_contrast_results.json').read_text()))
    return report['summary']


def render(rows, preview=None):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    with plt.rc_context({'svg.hashsalt': 'maintenance-estimate-severity-contrast-v1', 'svg.fonttype': 'none',
                         'font.family': 'DejaVu Sans', 'font.size': 10}):
        fig, axes = plt.subplots(1, 3, figsize=(12, 5.2), sharey=True)
        try:
            for ax, (metric, title) in zip(axes, METRICS):
                for y, row in enumerate(rows):
                    item = row['metrics'][metric]
                    value = item['mean']
                    lower, upper = item['bootstrap_percentile_95']
                    ax.errorbar(value, y, xerr=[[value - lower], [upper - value]], fmt='o',
                                capsize=5, color=('#1d6084', '#b54708', '#356b39')[y], markersize=7)
                    ax.annotate(f'{value:+.4f}', (value, y), xytext=(0, 12),
                                textcoords='offset points', ha='center', fontsize=10)
                ax.axvline(0, color='#555555', linestyle='--', linewidth=1)
                ax.set_title(title, fontsize=11)
                ax.set_xlabel('Change: ±50% minus ±25% (min)')
                ax.set(yticks=range(len(rows)),
                       yticklabels=[f"{r['technicians']} technician" + ('s' if r['technicians'] != 1 else '') for r in rows],
                       ylim=(2.65, -.65))
                ax.grid(axis='x', alpha=.2)
                ax.margins(x=.3)
                ax.spines[['top', 'right']].set_visible(False)
            fig.suptitle('Synthetic maintenance: direct estimate-severity contrast\nSame 30 workloads; five paired error draws per workload; 60-min aging override', fontsize=14, y=.98)
            fig.text(.5, .07, 'Points: workload-mean differences; whiskers: pointwise 95% bootstrap across 30 workloads. Panels use different scales.',
                     ha='center', fontsize=9)
            fig.text(.5, .025, 'Conditional on five fixed error draws; 2,000 resamples. Not individual-job bounds or an operational forecast.',
                     ha='center', fontsize=9)
            fig.subplots_adjust(top=.76, bottom=.25, left=.12, right=.98, wspace=.4)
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
        raise SystemExit(f'Severity-contrast chart failed: {error}') from error
    print('PASS: full 990-scenario source and direct contrasts verified; ' + ('SVG matches committed bytes' if args.check else 'SVG regenerated'))


if __name__ == '__main__':
    main()
