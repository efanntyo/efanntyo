# Arrival-pattern sensitivity with identical repair work

This original synthetic evaluation compares the existing uniform-arrival baseline with regular spacing and two arrival bursts. It holds **40 repairs, their exact duration sequence and total repair work fixed within each seed**. It does not use factory logs or calibrate an operational arrival process.

## Run and verify

From the repository root with Python 3.11+, no installation or external service:

```sh
python3 experiments/maintenance/demo_arrivals.py
```

On Windows use `py`. The walkthrough also works by absolute script path from another directory. It recomputes the complete report, compares all per-seed/per-model/per-capacity scenarios with the saved JSON, independently compares uniform scenarios/summary with `batch_results.json`, and prints a compact result only after both checks pass. Expected fields: `checks_passed: true`, `scenario_count: 270`, `uniform_matches_batch: true`. [Complete expected walkthrough output](arrival_sensitivity_demo_results.json).

For full results or a small protocol smoke:

```sh
python3 experiments/maintenance/arrival_sensitivity.py
python3 experiments/maintenance/arrival_sensitivity.py --seeds 0 1 --technicians 1 2 --resamples 100
```

Defaults: seeds 0–29, capacities 1/2/3 and 2,000 bootstrap resamples with seed 20261130. Inputs require at least two distinct nonnegative integer seeds, distinct positive capacities and at least 100 resamples. Order of seed/capacity arguments does not affect the report. The fixed protocol requires 40 arrivals inside `[0,480)`; an out-of-window generated arrival aborts rather than changing admission between models.

## Controlled workload

The baseline generator returns sorted uniform arrival times `a` and uniform 10–40 minute repair durations. Each alternative keeps the duration attached to the same **arrival rank**, so queue service order and sampled total work are identical. No new random numbers are drawn for alternatives.

| Model | Arrival times in minutes within a 480-minute shift | Shared control |
| --- | --- | --- |
| Uniform | Original sorted uniform draws | Exact original baseline |
| Regular | `6 + 12*i`, i=0..39 | Same duration at each rank |
| Two bursts | `90+a/4` for a<240; otherwise `330+(a-240)/4` | Monotone mapping into `[90,150)` and `[330,390)` |

Uniform and two-burst arrivals have theoretical mean 240 minutes; regular arrivals have exact mean 240. Their **realized** seed means differ: across these 30 seeds the average is 236.670884/240/239.167721 minutes respectively. The full report includes per-seed arrival means/ranges and common service totals. Timing phase, spacing and clustering change together; this is not an isolated equal-sample-mean variance experiment.

All models use the same FCFS queue and identical technicians. Jobs arriving before shift end are scheduled to completion even beyond the horizon; mean waiting time covers all 40 arrivals, while completion/utilization are clipped to 480 minutes. This is a fixed-count finite-shift experiment, not a Poisson/renewal arrival model or stationary queueing formula.

## Actual results — 8 December 2026

![Arrival-pattern comparison with pointwise bootstrap intervals](arrival_sensitivity_comparison.svg)

Each panel uses its own vertical scale. Points are means of 30 seed-level mean waits; bars are pointwise 95% percentile bootstrap intervals. Intervals concern the mean under these assumptions, not individual repair waits, a real factory forecast or simultaneous confidence across every comparison.

| Pattern, two technicians | Mean wait, minutes | 95% interval for mean | Paired change vs uniform, minutes | 95% paired interval |
| --- | ---: | --- | ---: | --- |
| Uniform | 36.7290 | 30.0262–44.4231 | 0 baseline | — |
| Regular | 18.5357 | 14.4767–23.1600 | −18.1933 | −23.6728–−12.8131 |
| Two bursts | 100.9993 | 93.8811–108.7790 | +64.2703 | 60.4691–67.7028 |

Within each seed all patterns have the same repair total. Across seeds those totals have mean 1,001.909085, minimum 924.215843 and maximum 1,113.235752 minutes. Thus the burst comparison does not add repair work; it changes when work arrives. The observed difference applies to this particular two-window mapping and service-order pairing. It does not establish that every burst process behaves this way or determine an appropriate staffing level.

[Full 270-scenario report](arrival_sensitivity_results.json) contains each seed/model/capacity result and every paired interval. The uniform subset equals the prior batch exactly. Pairing resamples seed-level differences, preserving shared repair work; it does not treat capacities or individual jobs as independent observations. Scenario mean waits are rounded to 0.01 minute before aggregation, matching the existing protocol.

## Reproduce the figure and validation

The simulation/demo/tests use only the standard library. Optional plotting uses the existing pinned Matplotlib requirement:

```sh
python3 -m pip install -r experiments/maintenance/requirements-plot.txt
python3 experiments/maintenance/plot_arrivals.py
python3 -m unittest discover -s experiments/maintenance -v
```

The renderer reads committed results and writes the SVG, with a fixed SVG hash salt and no date metadata; it does not rerun or alter the evaluation. Matplotlib 3.10.8 was used for this figure. The preview was visually checked for labels, intervals and separate-scale disclosure.

CPython 3.12.16/Linux: 38 maintenance tests passed, including eight new experiment/walkthrough tests. Controls cover exact boundary mapping, unchanged duration order/totals, a hand-calculated 40-job queue, independent uniform-baseline equivalence, deterministic configuration ordering, invalid configuration and actual CLI failure. The walkthrough refuses per-scenario drift even when aggregate values are unchanged, and separately refuses baseline drift. CI recomputes the full report and requires an exact snapshot match. No historical baseline/report or queue implementation was changed.

Efanntyo implemented this evaluation, mapping, tests, chart and runnable walkthrough using existing original portfolio simulation/bootstrap helpers. No upstream simulation engine or company/client data is included. Next: a separately defined priority/preventive-reactive policy comparison and broader arrival scenarios, with explicit pairing and limitations before interpreting any result operationally.
