# Aging-threshold sensitivity

## Reproduce

Python 3.11+, standard library only, from the repository root:

```sh
python experiments/maintenance/demo_thresholds.py
python -m unittest discover -s experiments/maintenance -v
```

The walkthrough regenerates the complete [threshold report](threshold_results.json), checks every metric/trace hash against saved evidence, verifies the digest of the complete earlier [60-minute aging report](aging_results.json), and checks its workload IDs and 60-minute scenario projections. It prints [compact output](threshold_demo_results.json) only after all checks pass. Paths are module-relative; no credentials, external services or operational records are needed. Existing optional plotting tests require the pinned plotting dependency.

To emit all evidence separately:

```sh
python experiments/maintenance/threshold_sensitivity.py > /tmp/threshold-regenerated.json
diff -u experiments/maintenance/threshold_results.json /tmp/threshold-regenerated.json
```

## Protocol

This exploratory extension compares **30, 60 and 120 minutes** on the same 30 seeds, 40 jobs per seed and 1/2/3 technicians: **270 threshold scenarios**. The 60-minute report remains unchanged. Every threshold reuses the existing nonpreemptive `schedule_aging` function, the identical arrival/duration pairs, horizon and tie-breaks. No new scheduling algorithm or repair-duration estimate is introduced.

At a free-technician dispatch, the oldest waiting job overrides shortest-available ordering if its age meets the inclusive threshold. The threshold is not a maximum waiting-time guarantee: technicians may already be busy. Full job traces are reproducible from the seeds and scheduler; their hashes are recorded. `aged_dispatches` includes dispatches with only one waiting job and does not count jobs helped.

These parameter values extend a previously inspected 60-minute experiment. They are not a preregistered optimization search, independently selected operational settings or a tuned recommended threshold.

## Measured changes

For **two technicians**, below is **named threshold minus 60 minutes** on paired seeds. Units are minutes; each maximum is measured inside its seed before averaging paired differences.

| Threshold | Mean wait, all arrivals | Maximum wait | Long-job mean wait |
| --- | ---: | ---: | ---: |
| 30 | +1.8747 [1.4546, 2.2850] | −7.5174 [−10.6914, −4.4484] | −3.1363 [−4.3080, −1.9704] |
| 120 | −3.2457 [−4.4031, −2.1543] | +25.9643 [19.0758, 32.4632] | +4.9108 [2.8702, 7.0890] |

Brackets are **pointwise** 95% percentile bootstrap intervals using 2,000 paired-seed resamples and fixed bootstrap seed 20261130. They are not simultaneous coverage across the sweep, confidence bounds for individual jobs, or real-factory uncertainty. Existing rounding is preserved: all-arrival mean wait to 0.01 minutes, maximum/long-job mean to 0.0001 before resampling. Long jobs exceed 25 minutes and exist in every default workload.

The shorter override gives up mean-wait efficiency while reducing maximum and long-job delay relative to 60 in this setup. A longer override moves the trade-off in the other direction. No threshold is universally best; no cost weights, service levels or staffing recommendation were supplied. Do not select an operational setting just from pointwise interval signs.

## Validation and boundaries

Five new test methods check 0/60/large-threshold controls against existing policies, exact 60-minute traces, configuration ordering/domain rejection, seed-level summary and paired arithmetic, altered report/baseline/control failure, and a real portable full-report walkthrough. At extreme thresholds selection-reason tags differ, so only metrics are compared with the old policies; the 60-minute trace hash must match exactly.

Earlier scheduler/generator/bootstrap source and historical reports/plots are preserved. This report assumes exact repair durations known at arrival and a finite synthetic workload; it does not implement duration-estimate errors, priority classes, preventive maintenance or prove starvation freedom under infinite arrivals. Snapshot equality establishes consistency, not authenticated provenance. Continue duration-estimate sensitivity before operational interpretation.

Original Efanntyo evaluation code under MIT, reusing this repository's scheduler/generator/bootstrap helpers; no adapted upstream implementation or confidential data. This is new portfolio work, not historical client delivery or another showcase repository.
