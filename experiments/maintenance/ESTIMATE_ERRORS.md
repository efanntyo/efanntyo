# Paired synthetic duration-estimate error study

```sh
python experiments/maintenance/demo_estimate_errors.py
python -m unittest discover -s experiments/maintenance -p test_estimate_errors.py -v
```

Python 3.11+, standard library only. The portable walkthrough regenerates the **complete** [seed-level report](estimate_error_results.json), compares it with saved evidence and prints [this summary](estimate_error_demo.json). Changed seed rows/hashes also fail, even when aggregate means remain identical. This is reproducibility checking, not authenticated historical evidence.

## Protocol

Use the same 40-job workloads for seeds 0–29, capacities 1/2/3 and the existing 60-minute aging override: **270 scenarios**. Each workload retains exact arrivals, job IDs and actual repair durations across models. Estimates are aligned to input IDs, generated once per seed/model and shared across technician counts. Jobs are nonpreemptive; only arrived waiting jobs compete. Actual durations determine completions and metrics; no future arrivals become candidates.

| Model | Supplied estimate | Purpose |
| --- | --- | --- |
| perfect | actual duration | Ideal-information reference |
| common_double | 2 × actual duration for every job | Negative control: common scale bias preserves all priority orderings |
| binary_noise | actual × independently drawn 0.5 or 1.5 | One deliberately specified relative-error sensitivity |

Noise uses Python Random(workload seed + 20261215), one equal-probability choice per input job, in original input order. Expected multiplier is one, but realized estimates need not sum to actual work. This is **synthetic corruption of known durations**, not an estimator with access to real future durations, learned forecasting, calibrated uncertainty or representative company errors. One error realization per workload seed; no independent within-workload error-replication design.

Each scenario records estimate/trace SHA-256, actual repair minutes and three waiting metrics. Workloads are separately hashed. Compare each model minus perfect on the **same seed and capacity**; bootstrap paired seed-level differences with 2,000 draws (seed 20261130). Intervals are pointwise 95% percentile intervals across 30 synthetic workloads, not simultaneous bands, prediction intervals or individual wait bounds. Mean-wait inputs use the scheduler's 0.01-minute rounding; maximum/long-job inputs use 0.0001-minute rounding. Long jobs retain actual duration >25 minutes; no undefined statistic is silently replaced with zero.

## Observed two-technician result

| Binary-noise minus perfect, minutes | Mean change | Pointwise 95% interval |
| --- | ---: | --- |
| Mean wait | +1.6807 | [1.2116, 2.1570] |
| Maximum wait | −0.6770 | [−2.7939, 1.5156] |
| Long-job mean wait | −2.7530 | [−3.8221, −1.6996] |

Common doubling gives exactly zero paired changes at every capacity, as expected for order-only use of estimates. Binary errors increase overall mean wait while lowering long-job mean wait in this design; maximum-wait interval spans zero. These are different metrics and a deliberately limited workload/error model, not evidence of a generally better policy, operational forecast quality or staffing advice.

Five new methods verify input/model controls, perfect/common-scale ordering versus the existing exact-duration scheduler, preserved physical work, paired arithmetic, deterministic regeneration, invalid configurations, corrupt evidence and actual portable CLI output. Scheduler/generator/bootstrap and all earlier reports remain unchanged. Next vary error severity, add independently replicated errors per workload and inspect dispatch/aging mechanisms before broader conclusions. Original Efanntyo MIT work, synthetic data only.
