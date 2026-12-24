# Replicated estimate-error severity study

## Explicit error-stream selection — 24 December 2026

### One-command real-CLI walkthrough

```sh
python3 experiments/maintenance/demo_noise_stream.py
```

Python 3.11+, standard library only; no installation, manual server, plotting package or fixed working directory is required. The command runs the actual replication CLI in three owned subprocesses: historical omission, stream 0 and stream 1. Each report contains 990 scenarios. It verifies the entire historical stdout against saved evidence, selected metadata, all 30 paired workload hashes/perfect controls/actual-repair totals, distinct default error-draw sets, and CLI rejection of `-1`/`true` with no JSON. Every full report is hashed, including unplotted records, and the complete compact result must match the [saved output](noise_stream_demo_results.json) before any success is printed.

Expected output has `checks_passed: true`, three report hashes, `total_scheduled_scenarios: 2970`, and `workload_inference_units_per_report: 30`. **The same 30 workloads are reused; this is not 90 independent workloads.** Hash comparison checks same-author reproducibility, not authenticated historical execution, statistical independence or adequate draw counts. No new uncertainty estimate is calculated. Each child is bounded to 60 seconds, output is captured before verification, and the script opens no report output file. Caller files are left intact. To retain stdout, choose a new output path yourself; ordinary shell redirection has its usual overwrite behavior.

Three regression methods check complete portable output/caller retention, changed or Boolean-coerced saved evidence refusing success without replacement, and actual copied runtime mutants that ignore a selector or corrupt a late stream-1 trace record. Run `python3 -m unittest discover -s experiments/maintenance -p test_demo_noise_stream.py -v`. The existing CI job also compares the real command's complete stdout to the saved output. Original estimator, RNG, source reports and earlier figures are unchanged by this walkthrough.

The estimator API and real CLI now accept an optional nonnegative integer stream selector:

```sh
# Historical protocol and complete saved report remain unchanged:
python3 experiments/maintenance/estimate_replications.py
# A separately named error draw set, keeping the same 30 workloads:
python3 experiments/maintenance/estimate_replications.py --noise-stream 0
python3 experiments/maintenance/estimate_replications.py --noise-stream 1
python3 -m unittest discover -s experiments/maintenance -p test_noise_stream.py -v
```

Python callers use `run_experiment(..., noise_stream=0)` or `estimates_for(..., noise_stream=0)`. Both arguments are keyword-only. Omitted/`None` preserves the exact original RNG strings, configuration keys, scenarios and serialized default report. Explicit **0 is a new stream**, not an alias for omission. Its key is `maintenance-estimate-severity-v1:{seed}:{replicate}:stream:{noise_stream}`. The report adds `configuration.noise_stream` and records that complete protocol. A selected stream is deterministic; amplitudes and capacities still share sign draws within each workload/replicate. Workload generation, arrivals, actual repairs, perfect controls, bootstrap seed and workload-level averaging remain unchanged.

This enables future checks with fresh named error draws rather than repeatedly extending only the historical prefix. Different names are separately seeded pseudorandom streams, **not proof of statistical independence**. This increment does not select adequate draw counts, estimate Monte Carlo error, provide hierarchical intervals, expand the 30-workload cohort or establish convergence. Do not pool stream reports as independent workload samples. Keep paired workload/control identity visible in any later cross-stream analysis. The existing nested sensitivity checker rejects mismatched source configurations instead of mixing namespaces.

Boolean/negative/non-integer selectors fail before workload generation in the Python API. Invalid CLI values exit 2 with no JSON; no output file is opened. The CLI's full report goes to stdout and runs from another cwd. Four added methods cover exact RNG keys and severity pairing, unchanged workload/control/repair records and inference counts, early invalid-input rejection, and actual portable CLI/full-report equality plus caller-file retention. The default five-draw report and every earlier saved result/figure are retained. These are original synthetic portfolio controls, with no dependency/upstream code or client-history change.

Python 3.11+, standard library only, from the profile root:

```sh
python experiments/maintenance/demo_estimate_replications.py
python -m unittest discover -s experiments/maintenance -p test_estimate_replications.py -v
```

The portable walkthrough recomputes the [full seed/replicate evidence](estimate_replication_results.json), compares the entire saved report and verifies all historical perfect-estimate controls before printing [this summary](estimate_replication_demo.json). Workload and every estimate/trace hash remain inspectable. Checks detect changed unplotted rows, not just aggregate drift. This verifies reproducibility, not authenticated historical execution.

## Paired design and unit of inference

Keep 30 workload seeds (0–29), 40 jobs per workload, three capacities (1/2/3), 480-minute shift and 60-minute aging override. Preserve actual arrivals, job IDs and repair durations. For each workload, run one perfect-estimate control per capacity, plus five independently seeded error replicates at each of two amplitudes. Total: 30 × 3 × (1 + 2 × 5) = **990 scenarios**.

For workload seed s and replicate r, initialize `random.Random(f'maintenance-estimate-severity-v1:{s}:{r}')`. Draw one sign from (-1,+1) per job in original input order, and set estimate = actual duration × (1 + amplitude × sign). Amplitudes 0.25 and 0.5 therefore produce 0.75/1.25 and 0.5/1.5 multipliers. The same sign stream is paired across amplitudes and reused across capacities. These are deterministic, separately seeded pseudorandom error draws, not calibrated real-world forecasting errors. Actual durations determine all physical completions; estimates only rank arrived waiting jobs.

For each **workload/capacity/amplitude**, subtract that workload's perfect-control metric from each noisy replicate, then average those five paired differences. Bootstrap the **30 resulting workload-level means** with 2,000 draws, seed 20261130. Do not pool 150 replicate rows as independent workloads. Intervals are pointwise percentile 95% intervals for the finite five-draw error average across synthetic workloads; they are not a full hierarchical/nested bootstrap, operational forecast confidence, individual waiting-time bounds or simultaneous bands. Scheduler rounding remains 0.01 minutes for mean wait and 0.0001 for maximum/long-job means; long jobs use actual duration >25 minutes.

## Observed two-technician paired changes versus perfect

| Error amplitude | Metric (minutes) | Mean change | Pointwise 95% interval |
| --- | --- | ---: | --- |
| ±25% | Mean wait | +0.6037 | [0.3910, 0.8219] |
| ±25% | Maximum wait | −0.4633 | [−1.8220, 0.8650] |
| ±25% | Long-job mean wait | −1.2052 | [−1.8004, −0.6555] |
| ±50% | Mean wait | +1.4839 | [1.1691, 1.8077] |
| ±50% | Maximum wait | −0.0321 | [−1.7636, 1.7578] |
| ±50% | Long-job mean wait | −2.7705 | [−3.6995, −1.8935] |

Both maximum-wait intervals cross zero. Higher amplitude has a larger observed mean-wait increase here, but no direct amplitude-versus-amplitude interval is reported. Different metrics move in different directions; this does not select a universal optimum or staffing policy.

The earlier [single-draw study](ESTIMATE_ERRORS.md) and its chart retain their own RNG protocol and results. This new namespace/replication design does not replace its noisy rows or imply an algorithm improvement. Every perfect-estimate trace, estimate hash, workload hash, actual repair total and selected metric matches that earlier report exactly. Scheduler/generator/bootstrap and all old reports are unchanged.

Five new methods verify paired error streams/bounds/input preservation, independently reconstructed workload-mean/interval arithmetic, full evidence and historical-control corruption rejection, invalid settings and a portable actual CLI/full-summary comparison. Default report records five error replicates but only 30 inference units. Next add more within-workload draws or a justified hierarchical protocol, direct severity differences and broader error/arrival patterns before general conclusions. Original Efanntyo MIT work, synthetic data only; no upstream code/data adapted or historical client claim.

A separate [5/10/20-draw sensitivity evaluation](ESTIMATE_DRAW_SENSITIVITY.md) now extends the exact same draw namespace/prefixes and preserves this full five-draw report. It reports workload-level paired count contrasts, not a convergence or hierarchical-inference result.
