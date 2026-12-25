# Finite named-stream/count sensitivity

Implemented 25 December 2026. This extends the existing [nested-count study](ESTIMATE_DRAW_SENSITIVITY.md) with the [explicit stream selector](ESTIMATE_REPLICATIONS.md#explicit-error-stream-selection--24-december-2026), without changing either runtime or historical evidence.

```sh
# Python 3.11+, standard library only, from the profile root:
python3 experiments/maintenance/stream_count_study.py --check
# Complete compact analysis / complete eight source experiments:
python3 experiments/maintenance/stream_count_study.py
python3 experiments/maintenance/stream_count_study.py --trace
python3 -m unittest discover -s experiments/maintenance -p test_stream_count_study.py -v
```

Absolute script invocation also works from another cwd. `--check` regenerates all study cases and the historical 990-scenario control, compares complete evidence, and writes no output file. Changed evidence fails without success stdout or replacement. [Saved analysis](stream_count_study_results.json) retains source-report hashes, every workload/stream count difference and all reported summaries; `--trace` exposes the actual source cases behind those hashes. Same-author consistency is not authenticated execution or provenance.

## Fixed protocol and counts

Use workload seeds 0–29, 40 jobs per workload, two technicians, 480-minute horizon, 60-minute aging priority, ±50% estimate error, stream selectors 0/1/2/3, and draw counts 5/20. Within a named stream the five draws are an exact prefix of twenty, with shared workload, actual repairs and perfect-estimate control. Existing source evaluation checks prefix coverage/content, actual-repair totals and source mean/bootstrap arithmetic. Cross-stream construction checks the same configuration, workload hashes and complete perfect controls. Full source-report hashes include all scenario/trace-hash records.

| Count | Scheduled scenarios |
| --- | ---: |
| Four 5-draw experiments: 4 × 30 × (1+5) | 720 |
| Four 20-draw experiments: 4 × 30 × (1+20) | 2,520 |
| Study total, including repeated prefixes/controls | 3,240 |
| Distinct workload/stream/replicate configurations, shared controls deduplicated: 30 × (1+4×20) | 2,430 |
| Workload inference units | **30** |

The distinct-configuration count is not a count of distinct realized outcomes or independent observations. The CLI additionally reruns 990 historical scenarios as a preservation check; those are not included in the study total. It verifies the entire earlier five-draw report by typed digest, not just perfect rows. Source builders check internal consistency of supplied reports, not the independent truth of opaque trace hashes; the actual CLI regenerates reports and compares their complete recorded evidence.

For each workload/stream/metric, compute the mean noisy-minus-perfect change separately at five and twenty draws, then subtract **20 minus 5**. Average those four stream contrasts **within the workload**. Bootstrap the resulting **30 workload means**, with 2,000 resamples/seed 20261130 and pointwise percentile 95% intervals. No stream rows are pooled as new workloads. Existing scheduler/summary rounding remains; per-stream means are reported to four decimals. The descriptive stream range is the min/max of those four rounded means, **not a confidence interval**. The nested prefixes and correlated metrics remain visible.

## Observed conditional results

Minutes; positive means the 20-draw average is higher than the 5-draw average under this finite selected protocol. These are changes in an estimate-error experiment, not an improvement in the scheduler.

| Metric | Mean across selected streams/workloads | Pointwise 95% workload bootstrap | Descriptive range of four stream means |
| --- | ---: | --- | --- |
| Mean wait | +0.0340 | [-0.0128, 0.0826] | [-0.0425, 0.1046] |
| Maximum wait | -0.0884 | [-0.4044, 0.1877] | [-0.4075, 0.1709] |
| Long-job mean wait | -0.0737 | [-0.2090, 0.0621] | [-0.2892, 0.0838] |

All three conditional intervals cross zero; each stream range includes both signs. This does **not** establish equivalence, convergence or adequate draw counts. Four fixed separately seeded pseudorandom streams do not prove statistical independence or characterize the distribution over all error streams. The intervals condition on these stream choices and resample workloads only. They are not hierarchical intervals, Monte Carlo standard errors, simultaneous bands, operational calibration, individual-job bounds or a staffing/policy recommendation. No tuning was performed to obtain a favorable stream.

## Validation and next work

Four methods verify independently reconstructed paired arithmetic/denominators on a three-workload fixture, shared-source-prefix/configuration/control drift and duplicate/Boolean stream rejection, invalid grids before experiments, and actual portable full `--check` plus late unplotted saved-record corruption refusal/caller retention. The first test expectations were corrected to use reported four-decimal range endpoints and a genuinely shared-prefix corruption case; no study value changed. Four existing nested-count methods also pass. Actual `--trace` verifies all eight source hashes and 3,240 scheduled cases. The existing CI test job runs the new full check; no new job/schedule/dependency is added.

Original MIT synthetic portfolio code only. Generator/scheduler/RNG/bootstrap, historical reports/figures, other showcases and the existing inspection delivery track remain unchanged. The next study should justify stream/count selection and a target Monte Carlo precision or broader workload model before making adequacy claims. The current result is a bounded sensitivity measurement, not a finished adequacy analysis.
