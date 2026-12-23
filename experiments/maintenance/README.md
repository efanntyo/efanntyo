# Maintenance queue simulation

Compare one, two and three technicians using identical synthetic failure arrivals and repair durations. This connects Python automation and an electrical-engineering background without exposing company data.

![Synthetic maintenance queue comparison](comparison.svg)

[Reviewer walkthrough: setup, result interpretation and safe failure checks](VERIFYING_RESULTS.md).

## Try and verify

```bash
git clone https://github.com/efanntyo/efanntyo.git efanntyo-portfolio
cd efanntyo-portfolio
python3 experiments/maintenance/demo.py
```

On Windows, use `py experiments/maintenance/demo.py`. The script uses no external packages, compares the computed seed-42 result with the committed JSON and prints `checks_passed: true`. It can also be launched using an absolute script path from another directory.

Expected mean waits for one, two and three technicians: **207.07, 25.05 and 6.29 minutes**. These are synthetic results for one specified workload. [Engineering notes](ENGINEERING.md) explain the model and contribution boundary.

```bash
cd experiments/maintenance
python simulate.py --seed 42
python -m unittest -v
python render_results.py
```

Python 3.11+; standard library only. `sample_results.json` contains the actual seed-42 output.

Model: 40 jobs with uniform arrival times during a 480-minute shift, uniform 10–40 minute service times, one shared first-come-first-served queue and identical technicians. Jobs are scheduled to completion even when service extends past shift end. Mean wait covers all admitted arrivals; utilization and completion counts are clipped to the shift. One job is not a full machine reliability model.

These are illustrative assumptions, not measured factory performance or a staffing recommendation. No preventive maintenance, travel, skills, spares or repeat failures are modeled. The original seed-42 walkthrough remains unchanged; the separate multi-seed experiment below estimates simulation uncertainty. Waiting-job priorities are evaluated below; preventive/reactive policies remain planned.

## Multi-seed experiment

From the repository root:

```bash
python3 experiments/maintenance/batch.py
python3 -m unittest discover -s experiments/maintenance -v
```

The batch uses 30 distinct workload seeds (0–29), identical jobs across technician counts within each seed and 2,000 bootstrap resamples. It outputs every run plus aggregate and paired-difference intervals. No dependency installation is needed.

![Multi-seed mean waits and bootstrap intervals](batch_comparison.svg)

| Technicians | Mean wait, minutes | 95% bootstrap interval for the mean |
| --- | --- | --- |
| 1 | 266.0710 | 251.9207–281.8429 |
| 2 | 36.7290 | 30.0262–44.4231 |
| 3 | 5.7063 | 4.3447–7.1304 |

[Full generated JSON](batch_results.json) · [Method, paired comparisons and limitations](MULTISEED.md). These intervals concern the mean under the synthetic model, not the range of individual jobs or a real factory forecast.

To draw the chart, install the optional plotting dependency in a virtual environment and run:

```bash
python3 -m pip install -r experiments/maintenance/requirements-plot.txt
python3 experiments/maintenance/plot_batch.py
```

The simulation and CI snapshot checks remain standard-library only. This is a development milestone, not a production planning application.

## Workload sensitivity

Compare 20, 40 and 60 synthetic jobs with the same 30 seeds and three capacities:

```bash
python3 experiments/maintenance/sensitivity.py
```

This adds 270 scenario results, seed-paired changes relative to 40 jobs, and 95% bootstrap intervals. For two technicians, mean wait rises from 36.7290 to 139.8013 minutes between 40 and 60 jobs; the paired increase is 103.0723 minutes [95.2238, 110.5761]. The original 40-job baseline is unchanged. [Quick verification, chart, full results and limitations](SENSITIVITY.md). At that increment the suite had 55 maintenance tests; arrival-pattern and waiting-job policy evaluations are available below.

To recompute and verify the complete evaluation with a compact result, run `python3 experiments/maintenance/demo_sensitivity.py` from the repository root (Windows: `py`). It checks all scenario traces and the independent 40-job baseline, then prints `checks_passed: true`, 270 scenarios and the two-technician results. It needs no external dependency or Unix command. [Expected output](sensitivity_demo_results.json).

## Repair-duration distributions

Run `python3 experiments/maintenance/service_variability.py` for a separate 270-scenario comparison of uniform, constant and two-point repairs with the same theoretical 25-minute mean and identical arrival times. It reports realized service totals and paired changes, not just point estimates. Five of six paired intervals include zero; do not infer a universal variability effect or staffing recommendation. [Protocol, chart, full output and verification](SERVICE_VARIABILITY.md).

Verify the complete repair-duration report and its independent uniform baseline with `python3 experiments/maintenance/demo_service_variability.py` (Windows: `py`). It prints a compact result only after both checks pass. [Expected output](service_variability_demo_results.json).

## Numeric input validation

The `simulate()` Python API now rejects non-finite minutes, booleans/non-numeric values and overflowing completion/capacity arithmetic with `ValueError`. This fixes silently accepted NaN/infinite repairs and invalid horizon metrics; ordinary synthetic results are unchanged. [Reproduction, runnable checks and exact contract](INPUT_VALIDATION.md).

## Arrival patterns with the same repair work

Run `python3 experiments/maintenance/demo_arrivals.py` for a full-report/baseline-checked 270-scenario comparison of uniform, regular and two-burst arrivals with identical repair durations/order within each seed. For two technicians the burst mapping raises mean wait from 36.7290 to 100.9993 minutes; the seed-paired increase is 64.2703 [60.4691, 67.7028]. This is a fixed-count synthetic timing experiment, not a factory forecast. [Mapping, chart, reproducibility and limitations](ARRIVAL_PATTERNS.md).

## Waiting-job policies

Run `python3 experiments/maintenance/demo_policies.py` for a verified 180-scenario FCFS/shortest-available comparison with identical workloads, raw trace hashes and paired intervals. At two technicians, mean wait falls by 8.3433 minutes while long-job mean wait rises by 10.6534 minutes and mean seed-level maximum wait rises by 126.0828 minutes. Exact repair duration is assumed known at arrival; this is a synthetic trade-off, not a production scheduling recommendation. [Protocol, complete results, hand-calculated example and limits](POLICIES.md).

To inspect the actual paired jobs behind these averages, run `python3 experiments/maintenance/demo_policy_trace.py` (add `--full` for both raw technician timelines). In fixed seed0, job16 waits 31.658423 minutes under FCFS and 291.499570 under shortest-available despite a lower overall mean. [Verified per-job walkthrough and limits](VERIFYING_POLICY_TRACES.md).

## See the policy trade-off on a timeline

[Verified timeline and reproduction instructions](POLICY_TIMELINE.md) plot all 40 jobs for each policy at seed 0/two technicians, on one shared time scale. Highlighted job 16 waits longer even though the mean improves; after-shift work remains visible. The plot generator verifies the saved workload/trace hashes before rendering. At that increment the maintenance suite had 59 tests when the optional pinned plotting dependency is installed; the core simulation remains dependency-free.

![Synthetic paired job timelines](policy_trace_comparison.svg)

## Test a waiting-age override

Run `python experiments/maintenance/demo_aging.py` from the repository root for the [270-scenario aging evaluation](AGING.md). The new scheduler chooses the oldest waiting job once its age reaches 60 minutes at a technician dispatch; otherwise it chooses the shortest available repair. All 30 seeds use identical jobs across three capacities and three policies. The report exposes average/maximum/long-job wait changes against both existing controls, with paired bootstrap intervals. Earlier simulation reports remain unchanged. At that increment the suite had 67 tests with optional plotting dependencies installed.

## Aging-threshold sensitivity

[Compare 30/60/120-minute overrides](THRESHOLDS.md) on identical workloads and inspect paired pointwise intervals with `python demo_thresholds.py` from this directory (or `python experiments/maintenance/demo_thresholds.py` from the repository root). The prior 60-minute report is preserved; these are trade-offs, not recommended operating parameters.

The [verified threshold figure](THRESHOLDS.md#verified-visualization) presents the two-technician paired mean/maximum/long-job trade-offs with pointwise intervals. Its check command recomputes full evidence before comparing SVG bytes; existing reports remain unchanged.

## Supplied duration estimates

[Run the hand-calculated estimate example](ESTIMATES.md): `python demo_estimates.py` here, or `python experiments/maintenance/demo_estimates.py` from the repository root. It separates estimated selection from actual service times and preserves the old default path. The [270-scenario error study](ESTIMATE_ERRORS.md) and [990-scenario replicated severity study](ESTIMATE_REPLICATIONS.md) extend this example; no operational forecast is claimed.

## Direct severity differences

[Compare ±50% with ±25% directly](ESTIMATE_SEVERITY_CONTRAST.md) using matched error draws within each of 30 workloads. Run `python3 experiments/maintenance/demo_estimate_severity_contrast.py` from the repository root to recompute all 990 source scenarios and the complete contrast report. For two technicians, all-arrival mean wait increases by 0.8801 minutes [0.6981, 1.0816], while the maximum-wait interval includes zero. These are conditional, pointwise synthetic intervals, not individual-job bounds. The current maintenance suite has 101 test methods with the optional plotting dependency installed.

The [verified severity-contrast figure](ESTIMATE_SEVERITY_CONTRAST.md#verified-visualization) displays all three capacities with zero lines and separate metric scales. Its optional `--check` command regenerates the full source and contrast evidence before checking SVG bytes.

## Shared statistics boundary — 19 December 2026

[Finite-number and interpolation regression](STATISTICS_BOUNDARY.md) rejects NaN/infinity/boolean observations and invalid probabilities, and keeps interpolation between opposite finite extremes finite. Run `python -m unittest discover -s experiments/maintenance -p test_batch.py -v` from the repository root for all eight batch methods. Existing generated workloads, reports/charts and statistical assumptions are retained; this is a helper correctness repair, not new model calibration.

The portable statistics walkthrough is now `python3 experiments/maintenance/demo_statistics.py` from the repository root. It verifies 18 invalid cases, finite extreme/constant controls and all 90 original batch scenarios before printing [its complete output](statistics_demo_results.json). It fails nonzero without success stdout on damaged evidence or regressed arithmetic. Three subprocess controls cover portability, caller-file preservation and false-success prevention; the suite now contains 107 methods with optional plotting dependencies. [Run and interpret it](STATISTICS_BOUNDARY.md).

The [workload generator boundary](INPUT_VALIDATION.md#23-december--workload-generator-boundary) now rejects invalid horizons/counts before RNG draws. Empty valid generation remains supported; default workloads and historical measurements are unchanged. Run `python3 -m unittest discover -s experiments/maintenance -p test_events.py -v` from the profile root for the three focused methods.

The separate [5/10/20-draw sensitivity study](ESTIMATE_DRAW_SENSITIVITY.md) now checks nested noise prefixes and paired count differences using 30 workload inference units. Run `python3 experiments/maintenance/estimate_draw_sensitivity.py --check` from the profile root. Its 6,570 scheduled scenarios deliberately repeat prefixes; they do not establish convergence or operational uncertainty.

A [verified nine-panel draw-count interval figure](ESTIMATE_DRAW_SENSITIVITY.md#verified-interval-figure--23-december) now presents all capacities/metrics and preserves the finite-workload interpretation. With the existing optional plotting setup, run `python3 experiments/maintenance/plot_estimate_draw_sensitivity.py --check` from the profile root to regenerate full evidence before checking SVG bytes.
