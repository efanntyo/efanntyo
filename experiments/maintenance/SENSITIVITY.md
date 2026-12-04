# Job-count sensitivity — 2 December 2026

This development evaluation extends the existing synthetic FCFS repair queue with 20, 40 and 60 jobs per shift. It tests how the results change with admitted workload. Efanntyo added the experiment runner, paired load comparisons, regression fixtures and chart; the generator, queue implementation and original 40-job baseline are unchanged. No upstream simulation engine or company data is used.

## Run and verify

Python 3.11+ is required; verified locally on Python 3.12.16/Linux. From the repository root:

```bash
python3 experiments/maintenance/demo_sensitivity.py
```

On Windows use `py experiments/maintenance/demo_sensitivity.py`. No packages, shell redirection or Unix `diff` are needed. The command recomputes all 270 scenarios, compares the entire parsed report with the committed result and independently checks its 40-job summaries and run traces against `batch_results.json`. It resolves files beside the script, so an absolute script path also works from another directory. Any mismatch exits nonzero without printing a success report.

Expected output starts with `"checks_passed": true`, `"scenario_count": 270` and `"baseline_matches_batch": true`, followed by the two-technician results (mean waits 4.2980, 36.7290 and 139.8013 minutes) and paired load changes. [Complete compact walkthrough output](sensitivity_demo_results.json). This walkthrough does not validate factory assumptions or render a chart.

For the full experiment output and exact-byte snapshot check on a Unix shell:

```bash
python3 experiments/maintenance/sensitivity.py > /tmp/maintenance-sensitivity.json
diff -u experiments/maintenance/sensitivity_results.json /tmp/maintenance-sensitivity.json
python3 -m unittest discover -s experiments/maintenance -v
```

An empty diff and 26 passing tests are expected. CI runs all three walkthroughs and exact-byte checks for the batch, workload and repair-duration experiments. The simulation and walkthroughs use only the standard library; the portable walkthrough compares parsed JSON, while CI also checks serialization bytes.

For a smaller alternative experiment:

```bash
python3 experiments/maintenance/sensitivity.py --seeds 10 11 12 --job-counts 20 40 --technicians 1 2 --resamples 500
```

The default output contains `configuration`, nine `summary` entries, six `paired_changes` entries and 90 workload records in `runs`, each with three capacity scenarios: **270 simulated scenarios**. All inputs and seed-level outputs are in [the committed JSON](sensitivity_results.json). The 40-job summary and runs match [the earlier batch](MULTISEED.md).

## Protocol and results

Each load uses seeds 0–29, uniform arrivals over 480 minutes and uniform 10–40 minute repair durations. Jobs share one FCFS queue; each repair goes to the earliest available identical technician. Repairs may finish after shift end. Mean wait includes all admitted jobs, while utilization and completion counts retain the existing in-shift accounting.

For a fixed seed and count, each capacity receives exactly the same jobs. Across counts, restarting the same seeded generator preserves the first random draws: the 20-job set is nested within the 40-job set, and that within the 60-job set. These are prefixes **before arrival sorting**, not the earliest chronological jobs. Each load comparison pairs the seed-level means, which average different job cohorts. It does not measure the effect on a fixed set of individual repairs.

![Mean waiting time across workload counts](sensitivity_comparison.svg)

| Jobs per shift | Technicians | Mean wait (minutes) | 95% bootstrap interval for the mean |
| --- | --- | --- | --- |
| 20 | 1 | 51.0397 | 43.6286–59.3072 |
| 20 | 2 | 4.2980 | 3.2170–5.4767 |
| 20 | 3 | 0.6937 | 0.3913–1.0850 |
| 40 | 1 | 266.0710 | 251.9207–281.8429 |
| 40 | 2 | 36.7290 | 30.0262–44.4231 |
| 40 | 3 | 5.7063 | 4.3447–7.1304 |
| 60 | 1 | 510.1427 | 493.4742–527.4994 |
| 60 | 2 | 139.8013 | 130.1395–149.9697 |
| 60 | 3 | 31.2857 | 26.3032–36.6492 |

| Change from 40 to 60 jobs | Mean wait increase (minutes) | Paired 95% bootstrap interval |
| --- | --- | --- |
| 1 technician | 244.0717 | 236.7902–252.0537 |
| 2 technicians | 103.0723 | 95.2238–110.5761 |
| 3 technicians | 25.5793 | 21.2306–30.2160 |

For load changes, positive values mean more waiting: subtract the 40-job mean from the comparison-load mean within each seed, then bootstrap those 30 whole differences. This sign convention differs from the earlier batch's capacity *reduction* metric. Both 20-minus-40 and 60-minus-40 comparisons are saved in JSON.

The existing bootstrap routine takes 2,000 resamples with seed `20261130`, interpolates the 2.5th/97.5th percentiles and reports four decimal places. Inputs are the simulator's mean waits rounded to 0.01 minutes. Intervals describe uncertainty in the seed-level mean under this model, not an individual job, a next-shift forecast or model validity. The nine pointwise intervals are not simultaneous coverage guarantees. Lines connect only the three evaluated loads; they are not a fitted response model.

## Validation and limits

Four sensitivity tests cover hand-calculated means and paired changes, workload reuse across capacities, unchanged 40-job outputs, nested generator draws, order invariance and invalid configurations. Four walkthrough checks add real CLI execution from another directory, rejection of a changed per-run value with unchanged aggregates, independent baseline drift and a nonzero CLI failure without false success output. Together with the existing queue and bootstrap checks, all 26 tests pass. Both original snapshots and the seed-42 demo remain unchanged.

This is job-count sensitivity, not a change to the arrival-time or service-duration distributions. Fixed counts are not a Poisson failure process; nested samples are synthetic, not longitudinal factory measurements. No calibration, repeat failures, preventive maintenance, priorities, skills, travel, spares or technician heterogeneity is modeled. High loads produce waiting beyond shift end. These results are not a staffing recommendation or a completed planning application.

To regenerate the optional chart in a virtual environment:

```bash
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r experiments/maintenance/requirements-plot.txt
python3 experiments/maintenance/plot_sensitivity.py
```

Matplotlib is pinned to 3.10.8. The renderer reads committed JSON and writes the SVG beside the script plus a temporary PNG preview. Plotting is separate from the dependency-free simulation and CI snapshot path. Next work is explicit arrival/service-distribution sensitivity or a paired priority-policy experiment. No release tag is attached to this development milestone.

The separate [4 December repair-duration evaluation](SERVICE_VARIABILITY.md) now compares uniform, constant and two-point service while preserving this original experiment. The full maintenance suite has 26 tests; arrival-process and policy comparisons remain future work.
