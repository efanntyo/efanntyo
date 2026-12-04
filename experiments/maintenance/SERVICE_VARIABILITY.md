# Repair-duration sensitivity — 4 December 2026

This new portfolio evaluation compares repair-duration distributions while retaining the existing 40 uniformly timed arrivals, FCFS queue and technician accounting. Efanntyo added the paired runner, tests, complete results and chart. No upstream simulation engine, client code or factory data is used. It is a development experiment, not a complete planning application.

## Try and verify

After cloning this repository, run from its root:

```bash
python3 experiments/maintenance/demo_service_variability.py
```

Windows: `py experiments/maintenance/demo_service_variability.py`. Python 3.11+, no installation or plotting dependency required. An absolute script path also works from another directory. The walkthrough recomputes all 270 scenarios, compares the full parsed report (including every trace and realized service total) with the committed snapshot, and independently compares the uniform summaries/scenarios against the earlier batch. Only then does it print `checks_passed: true`, `uniform_matches_batch: true`, the three realized-work summaries and compact two-technician results. [Exact expected output](service_variability_demo_results.json).

A mismatch, missing file or malformed JSON exits nonzero without success output. This verifies reproducibility of the committed experiment, not the real-world validity of its assumptions. Four walkthrough regressions cover another working directory, per-run drift despite unchanged aggregates, independent baseline drift and a real failing CLI invocation.

## Full report and tests

Python 3.11+, standard library only. From the repository root:

```bash
python3 experiments/maintenance/service_variability.py > /tmp/service-models.json
diff -u experiments/maintenance/service_variability_results.json /tmp/service-models.json
python3 -m unittest discover -s experiments/maintenance -v
```

Expect an empty diff and **26 passing tests**. On Windows use `py`; the script emits JSON, while `diff` is a Unix comparison command. The walkthrough above performs the complete parsed comparison portably. The output contains configuration, realized service totals, nine summary rows, six paired changes and 90 seed/model records with three capacities each: **270 scenarios**. [Full generated output](service_variability_results.json). A smaller alternative is `python3 experiments/maintenance/service_variability.py --seeds 10 11 12 --technicians 2 3 --resamples 500`. At least two distinct nonnegative integer seeds, distinct positive capacities and 100 resamples are required.

## Protocol

| Model | Duration distribution | Theoretical mean | Theoretical variance |
| --- | --- | --- | --- |
| Uniform (original baseline) | Uniform between 10 and 40 minutes | 25 min | 75 min² |
| Constant | Every repair takes 25 minutes | 25 min | 0 min² |
| Two-point | 10 or 40 minutes, each probability 0.5 | 25 min | 225 min² |

For each seed 0–29, generate the original workload once. Retain every arrival time for all three models. Constant service replaces each duration with 25; two-point service maps the original uniform draw below 25 to 10, and draws at/above 25 to 40. This reuses the same underlying random draws rather than independently resampling model workloads. Within each seed/model, all capacities receive identical jobs. The original uniform branch matches the batch summary and every scenario exactly.

Equal theoretical means do **not** force equal realized total repair work in each finite sample. The 30-seed mean totals are 1001.909085 minutes (uniform), 1000 (constant) and 984 (two-point); ranges are 924.215843–1113.235752, exactly 1000 and 790–1120 respectively. Each seed/model total is recorded in JSON. The comparison therefore includes finite-sample changes in total work as well as distribution shape. It is not an experiment holding each workload's sum fixed.

## Measured mean waits

![Repair-duration sensitivity with separate capacity panels](service_variability_comparison.svg)

The panels use different y-axis scales. Points are means of the simulator's seed-level mean waits, each already rounded to 0.01 minutes. Whiskers are pointwise percentile-bootstrap 95% intervals from 2,000 whole-seed resamples, bootstrap seed `20261130`. They describe finite-seed mean uncertainty within this synthetic model, not uncertainty about real factory parameters.

| Model | Technicians | Mean wait (minutes) | 95% interval |
| --- | --- | --- | --- |
| Uniform | 1 | 266.0710 | 251.9207–281.8429 |
| Uniform | 2 | 36.7290 | 30.0262–44.4231 |
| Uniform | 3 | 5.7063 | 4.3447–7.1304 |
| Constant | 1 | 262.6380 | 254.7771–271.0546 |
| Constant | 2 | 33.3490 | 28.2458–38.8796 |
| Constant | 3 | 4.8100 | 3.8186–5.8760 |
| Two-point | 1 | 262.0330 | 241.0049–283.8142 |
| Two-point | 2 | 37.5593 | 30.4580–45.5435 |
| Two-point | 3 | 5.9583 | 4.4712–7.6042 |

For each paired change, subtract the uniform mean from the alternate-model mean **within the same seed**, then bootstrap those 30 differences. Positive means more waiting. The original workload/technician accounting is unchanged, including service beyond shift end and clipped in-shift utilization/completion counts.

| Alternate minus uniform | Technicians | Mean change (minutes) | Paired 95% interval |
| --- | --- | --- | --- |
| Constant | 1 | -3.4330 | -16.1188–8.4635 |
| Constant | 2 | -3.3800 | -8.1471–0.9707 |
| Constant | 3 | -0.8963 | -1.6381–-0.1675 |
| Two-point | 1 | -4.0380 | -13.3961–6.2219 |
| Two-point | 2 | 0.8303 | -1.5609–3.3024 |
| Two-point | 3 | 0.2520 | -0.5051–1.0394 |

Five of six paired intervals include zero. These finite-seed results do not establish a universal monotonic variability effect; in particular, the two-point sample has lower total work on average. The one interval excluding zero is pointwise, without a multiple-comparison correction. Neither the chart nor the intervals establish real-world staffing needs.

## Verification and limits

Four new tests cover exact duration thresholds/arrival preservation, a hand-calculated queue and paired difference, equality with the original batch, order invariance and invalid configurations. The 22-test suite and original seed-42 walkthrough pass. The original batch JSON still regenerates byte-for-byte; CI now checks the new snapshot too. Existing job-count sensitivity remains a separate experiment.

Uniform arrivals, fixed counts, independent synthetic repairs and identical technicians remain assumptions. There is no Poisson process, calibration, equipment dependence, priority/preventive policy, travel, spares or skills model. Bootstrap intervals are not next-shift prediction intervals or individual-job ranges. These results should not be presented as company performance or a client project.

To regenerate the optional chart, install the already pinned Matplotlib 3.10.8 dependency in a virtual environment and run `python3 experiments/maintenance/plot_service_variability.py`. See [plotting setup](SENSITIVITY.md). The renderer consumes committed JSON and writes SVG plus a temporary PNG preview; the simulation and CI do not require Matplotlib. Next work is an arrival-process or explicitly paired policy comparison, not a production release tag.
