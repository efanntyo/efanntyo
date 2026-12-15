# Supplied duration estimates: first runnable increment

## Try it

Python 3.11+, standard library only, from the repository root:

```sh
python experiments/maintenance/demo_estimates.py
python -m unittest discover -s experiments/maintenance -p test_estimates.py -v
```

The self-checking example prints [actual trace/metric output](estimates_demo_results.json) for three synthetic jobs and exits unsuccessfully if the hand-calculated dispatch order, waits or actual service times differ. It runs from any working directory using an absolute script path. Optional plotting dependencies are needed only for the separate chart tests.

## API and information boundary

From `experiments/maintenance/` (or with that directory on your Python path):

```python
from aging_policy import schedule_aging

jobs = [(0, 10), (1, 30), (2, 2)]  # arrival, actual duration
result = schedule_aging(jobs, 1, threshold=60, estimates=[10, 1, 20])
```

`estimates` is a new keyword-only optional iterable aligned to **original input job IDs**. It is copied before dispatch. Supply exactly one finite positive nonboolean number per input job, even for arrivals outside the horizon; malformed values/counts raise ValueError. Empty jobs plus empty estimates are valid. Inputs are not modified. Omitting estimates keeps the previous exact-duration control and its trace/metric format.

For supplied estimates:

1. Only arrived, waiting jobs are eligible. Already-running jobs are never preempted.
2. If any eligible job's wait meets the inclusive aging threshold, choose arrival, **estimate**, input index.
3. Otherwise choose **estimate**, arrival, input index.
4. Advance the service clock by the job's **actual duration**, not its estimate. Completion, utilization and long-job metrics use actual repair work.

The same-arrival aged tie uses estimates too, avoiding an accidental true-duration tie-break in this mode. New trace rows add `estimated_duration`; the fallback reason is `shortest_estimated`, while `aged_fcfs` still identifies the aging override. Estimates are fixed input for this run, not updated predictions or an estimator trained by the simulation. Future arrivals are not dispatch candidates. The existing simulator still has actual durations to generate physical completions; tests independently check estimate-only selection on the eligible set.

## Hand-calculated example

| Input job | Arrival | Actual duration | Supplied estimate |
| --- | ---: | ---: | ---: |
| 0 | 0 | 10 | 10 |
| 1 | 1 | 30 | 1 |
| 2 | 2 | 2 | 20 |

One technician, 60-minute override: exact-duration control dispatches `0,2,1` with waits `0,8,11` and mean 6.33 minutes. Supplied estimates dispatch `0,1,2` with waits `0,9,38` and mean 15.67. Both perform 42 actual repair minutes and finish at minute 42. The long job's wait falls 11→9 while overall mean/maximum wait increases. This demonstrates why a single aggregate cannot establish a better policy.

These are **three deliberately chosen jobs**, not a multi-seed error sensitivity study, forecast-quality measurement, uncertainty interval or staffing recommendation. The example uses arbitrary supplied values, not historical company estimates. The threshold is still a dispatch override, not a deadline guarantee.

## Validation and next increment

Six new test methods cover the hand example, perfect-estimate compatibility across seeds/capacities/thresholds, independent eligible-set dispatch and physical non-overlap controls, estimated aged ties/no preemption/lookahead, invalid domains/counts/input preservation/horizon alignment, and actual portable demo output. The previous 60-minute/threshold reports and SVG checks remain active with estimates omitted.

A [paired 30-seed estimate-error study](ESTIMATE_ERRORS.md) now implements a specific perfect/common-double/binary-noise protocol with seed-level trade-offs and pointwise uncertainty. Next vary severity and add replicated errors within workload. Do not treat this API/demo increment as that completed experiment or a learned forecasting model. Existing exact-duration reports remain valid for their stated assumptions; they do not establish robustness to estimate errors.

Original Efanntyo simulation work under MIT, extending this repository's scheduler. No upstream implementation adapted, confidential records or historical client-delivery claim.
