# Waiting-age override: paired policy evaluation

## Run the complete check

Python 3.11+, standard library only, from the repository root:

```sh
python experiments/maintenance/demo_aging.py
python -m unittest discover -s experiments/maintenance -v
```

The walkthrough regenerates the complete [aging report](aging_results.json), checks every saved result/trace hash, and verifies the full earlier policy report's digest plus its per-seed workload/scenario records. It then prints the [compact actual output](aging_demo_results.json). Paths are module-relative. Failed validation exits nonzero without success stdout. No service, credentials or company data is used. Optional plotting tests require the existing plotting dependency; this new simulation does not.

To emit the full regenerated evidence:

```sh
python experiments/maintenance/aging_policy.py > /tmp/aging-regenerated.json
diff -u experiments/maintenance/aging_results.json /tmp/aging-regenerated.json
```

## Implemented policy

`aging_policy.schedule_aging(jobs, technicians, threshold=60, horizon=480)` is a separate, original nonpreemptive scheduler. At each free-technician dispatch:

1. Consider only jobs which have arrived and are waiting.
2. If any has waited **at least 60 minutes**, select by arrival, duration, input index (oldest first).
3. Otherwise select by duration, arrival, input index (shortest first).

Jobs already in service are never interrupted. Future arrivals are not inspected for selection. Lowest technician ID breaks simultaneous availability ties. All arrivals before the 480-minute horizon are served eventually in the finite simulation, including completions after shift end. The threshold is a **dispatch-priority override, not a maximum wait or response-time guarantee**: all technicians may be busy. A hand-calculated test has a job wait 99 minutes under a 60-minute threshold. There is no claim about infinite arrival streams or starvation freedom.

Each raw trace includes the selection reason (`aged_fcfs` or `shortest_available`); its SHA-256 is saved. `aged_dispatches` counts dispatches which used the override, including cases with only one waiting job; it is not the number of jobs helped. The threshold can be changed through the scheduler/experiment API for later sensitivity work; the saved protocol uses 60, fixed before inspecting these outcomes. A zero-threshold control exactly matches existing FCFS; a sufficiently large threshold matches shortest-available on the tested finite workloads.

## Protocol and actual results

The default experiment uses 30 seeds (0–29), three capacities (1/2/3 technicians), 40 identical arrival/duration pairs per seed, and three policies: **270 scenarios**. Baseline FCFS/shortest-available scenarios come from the existing independently checked experiment. The older report, scheduler, generator and plots are unchanged; no previous measurement is replaced.

For **two technicians**, entries below are **aging minus the named control**, in minutes. Maximum wait is first measured within each seed, then differences are averaged across paired seeds; it is not a maximum across all jobs/seeds.

| Change | Mean wait, all arrivals | Maximum wait | Long-job mean wait |
| --- | ---: | ---: | ---: |
| Versus shortest-available | +5.1323 [3.2195, 7.2762] | −118.4948 [−161.0846, −81.2526] | −5.2276 [−7.5696, −3.1187] |
| Versus FCFS | −3.2110 [−3.7184, −2.7029] | +7.5880 [4.4238, 10.7279] | +5.4258 [4.2276, 6.6418] |

Brackets are pointwise 95% percentile bootstrap intervals: 2,000 paired-seed resamples, fixed bootstrap seed20261130. Mean waits are rounded to0.01 minutes and maximum/long-job means to0.0001 before resampling, matching the earlier protocol. A long job has duration greater than25 minutes; every default seed includes long jobs. The intervals describe variability across this synthetic workload generator, not real factory uncertainty, individual waiting-time bounds or simultaneous coverage across comparisons.

In the earlier fixed seed0/two-technician example, job16 waits31.658423 minutes with FCFS and291.499570 with shortest-available. Aging makes it wait72.259299 minutes—less than shortest-available, more than FCFS, and still greater than60. This example is explanatory; it is not substituted for the30-seed comparison.

The result is a trade-off, not a universally better policy. Aging reduces extreme delay compared with shortest-available while giving up some average-wait improvement; FCFS still has smaller maximum/long-job means in this setup. No cost weights, service levels or staffing recommendation are inferred.

## Validation and limits

CPython3.12.16/Linux: **67 maintenance tests passed** with optional Matplotlib installed, including eight new methods. Hand-calculated tests check the inclusive age boundary, fallback, no preemption/lookahead, threshold overrun, idle jumps and ties. Zero/large-threshold controls exactly match existing policies. An independent decision oracle checks all arrived/unserved jobs at every dispatch across five seeds and three capacities, plus unique identities, exact repair work and technician non-overlap. Other checks cover finite/empty/boundary inputs, paired arithmetic, configuration ordering, saved-evidence/baseline drift and the real portable walkthrough's exact stdout. CI runs this walkthrough; prior report reproductions remain enabled.

The scheduler uses list scans suitable for this small experiment, not an optimized production queue. Exact repair durations are assumed known at arrival. A separate [threshold sweep](THRESHOLDS.md) now compares 30/60/120 minutes while preserving this report. No estimated-duration error model, priority classes, preemption or preventive maintenance is implemented. Next: evaluate duration-estimate sensitivity before operational interpretation.

Original Efanntyo simulation/evaluation code under the repository MIT license. It reuses this portfolio's validation, generator, hashing and bootstrap helpers; no upstream implementation or confidential operational records were adapted. This is new synthetic portfolio work, not historical client delivery, and it does not add a fifth showcase repository.

## 14 December — optional supplied estimates

The [estimated-duration API increment](ESTIMATES.md) adds keyword-only `estimates` for dispatch ranking while actual service/metrics still use true repair durations. Omitted estimates reproduce this historical report and trace format. The existing results do not evaluate estimation errors; that paired study remains pending.
