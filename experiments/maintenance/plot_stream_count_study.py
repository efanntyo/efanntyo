"""Render verified per-stream and selected-stream count contrasts."""
import argparse
from copy import deepcopy
from io import BytesIO
import json
from pathlib import Path
from estimate_replications import run_experiment
from policy_comparison import digest
from stream_count_study import run_study

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / 'stream_count_study.svg'
METRICS = [('mean_wait_minutes_all_arrivals', 'Mean wait: all arrivals'),
           ('max_wait_minutes', 'Maximum wait'),
           ('long_job_mean_wait_minutes', 'Mean wait: repairs over 25 min')]


def chart_data():
    report, _ = run_study()
    expected = json.loads((ROOT / 'stream_count_study_results.json').read_text())
    if digest(report) != digest(expected):
        raise ValueError('complete stream/count evidence differs')
    historical = json.loads((ROOT / 'estimate_replication_results.json').read_text())
    if digest(run_experiment()) != digest(historical):
        raise ValueError('historical replication evidence differs')
    config = report['configuration']
    if (config['streams'] != [0, 1, 2, 3] or config['replicate_counts'] != [5, 20]
            or config['technicians'] != [2] or config['amplitudes'] != [.5]
            or config['seeds'] != list(range(30)) or config['bootstrap_resamples'] != 2000
            or config['bootstrap_seed'] != 20261130 or report['workload_inference_units'] != 30
            or report['total_scheduled_scenarios'] != 3240):
        raise ValueError('figure protocol differs')
    rows = [{'label': f"Stream {row['stream']}", 'metrics': deepcopy(row['paired_count_contrast']['metrics'])}
            for row in report['per_stream']]
    rows.append({'label': 'Mean of streams 0–3',
                 'metrics': deepcopy(report['selected_stream_mean_count_change'])})
    return rows


def render(rows, preview=None):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    with plt.rc_context({'svg.hashsalt': 'maintenance-stream-count-study-v1', 'svg.fonttype': 'none',
                         'font.family': 'DejaVu Sans', 'font.size': 10}):
        fig, axes = plt.subplots(1, 3, figsize=(13, 6.4), sharey=True)
        try:
            for ax, (metric, title) in zip(axes, METRICS):
                ax.axhspan(3.5, 4.5, color='#f4eee8', zorder=0)
                for y, row in enumerate(rows):
                    item = row['metrics'][metric]
                    low, high = item['bootstrap_percentile_95']
                    color = '#b54708' if y == 4 else '#1d6084'
                    # Separate interval/point artists do not assume mean lies within bounds.
                    ax.plot([low, high], [y, y], color=color, linewidth=1.5)
                    ax.plot([low, high], [y, y], linestyle='none', marker='|', color=color, markersize=9)
                    ax.plot(item['mean'], y, marker='D' if y == 4 else 'o',
                            color=color, markersize=6, linestyle='none')
                    ax.annotate(f"{item['mean']:+.4f}", (item['mean'], y), xytext=(0, 10),
                                textcoords='offset points', ha='center', fontsize=9)
                ax.axvline(0, color='#555555', linestyle='--', linewidth=1)
                ax.axhline(3.5, color='#999999', linestyle=':', linewidth=.8)
                ax.set_title(title, fontsize=11)
                ax.set_xlabel('20-draw minus 5-draw change (min)')
                ax.set(yticks=range(5), yticklabels=[r['label'] for r in rows], ylim=(4.65, -.65))
                ax.grid(axis='x', alpha=.2)
                ax.margins(x=.25)
                ax.spines[['top', 'right']].set_visible(False)
            fig.suptitle('Synthetic maintenance: error-draw count sensitivity\nTwo technicians; ±50% errors; same 30 workloads', fontsize=14, y=.98)
            fig.text(.5, .115, 'Points: 20-minus-5 workload contrasts. Whiskers: pointwise 95% workload bootstrap (2,000 resamples). Different panel scales.', ha='center', fontsize=9)
            fig.text(.5, .075, 'Orange diamond: average four streams within each workload, then bootstrap 30 means; not 120 independent rows.', ha='center', fontsize=9)
            fig.text(.5, .035, 'Conditional on chosen streams; no independence, equivalence, convergence or draw-adequacy claim. Descriptive ranges are in the table.', ha='center', fontsize=9)
            fig.subplots_adjust(top=.77, bottom=.25, left=.18, right=.98, wspace=.36)
            buffer = BytesIO()
            fig.savefig(buffer, format='svg', metadata={'Date': None})
            if preview is not None:
                fig.savefig(preview, dpi=140)
            return buffer.getvalue()
        finally:
            plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--preview', type=Path)
    args = parser.parse_args()
    try:
        if args.check and args.preview:
            raise ValueError('--check and --preview cannot be combined')
        output = render(chart_data(), args.preview)
        if args.check:
            if output != TARGET.read_bytes():
                raise ValueError('regenerated SVG differs')
        else:
            TARGET.write_bytes(output)
    except (ValueError, TypeError, KeyError, OSError) as error:
        raise SystemExit('Stream/count chart failed: ' + str(error))
    print('PASS: complete 3240-scenario study and historical 990-scenario control verified; '
          + ('SVG matches committed bytes' if args.check else 'SVG regenerated'))


if __name__ == '__main__':
    main()
