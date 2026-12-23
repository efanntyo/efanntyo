# Sensitivity to the number of estimate-noise draws

This separate original synthetic study compares **5, 10 and 20** draws per workload using the existing severity RNG/scheduler protocol. It does not replace the historical five-draw result, fit operational forecast errors, establish Monte Carlo convergence or implement hierarchical uncertainty.

## Run and inspect

Python 3.11+, standard library only, from the profile root:

```sh
python3 experiments/maintenance/estimate_draw_sensitivity.py
python3 experiments/maintenance/estimate_draw_sensitivity.py --check
# Inspect every source scenario record, including estimate/trace hashes:
python3 experiments/maintenance/estimate_draw_sensitivity.py --trace
python3 -m unittest discover -s experiments/maintenance -p test_estimate_draw_sensitivity.py -v
```

Use an absolute script path from another caller directory. The default prints the [complete compact report](estimate_draw_sensitivity_results.json); `--check` regenerates it and compares exact serialized evidence without replacement. Both also verify the full newly computed five-draw source against the historical [990-scenario evidence](estimate_replication_results.json). `--trace` emits all three full source reports plus the analysis; trace hashes are consistency references, not independent execution attestation or expanded job-level traces.

## Paired finite design

Keep 30 seeds 0–29, 40 jobs/workload, capacities 1/2/3, amplitudes ±25%/±50%, 480-minute shift and 60-minute aging override. Draw identities remain `maintenance-estimate-severity-v1:seed:replicate`, shared across amplitudes/capacities. The 5-draw runs are exact scenario prefixes of 10 and 20; workload/configuration, estimate/trace records and actual repair totals are checked before analysis. Missing/duplicate/changed prefixes or summary arithmetic fail.

Three source experiments schedule **990 + 1,890 + 3,690 = 6,570 scenarios**. These deliberately repeat prefixes and include perfect controls; there are **3,690 distinct scenario configurations**, not 6,570 independent observations. They provide only **30 workload inference units** at every draw count.

For each count/workload/capacity/amplitude, average the noisy-minus-perfect metric across that count's draws. Subtract the 5-draw average from the 10/20-draw average **within the same workload**, then bootstrap those 30 paired differences with 2,000 resamples/seed 20261130. Do not pool noisy rows, subtract interval endpoints or infer contrast significance from overlap of separate intervals. All intervals are pointwise percentile 95% intervals for this finite nested-noise protocol, not simultaneous bands or a nested/hierarchical bootstrap. Existing scheduler metric rounding remains in force.

The compact report retains all workload hashes/count means, source digests/scenario counts, count-specific summaries and paired count contrasts. Those source digests plus the runnable trace mode expose the actual inputs to the summaries; matching hashes do not prove external adoption or correctness beyond the checks.

## Observed two-technician changes: more draws minus five

Units: minutes. Each row uses the same 30 workloads; these are different finite averages of paired estimate-error changes, not new scheduling policies.

| Draws | Amplitude | Mean-wait change | Pointwise 95% interval | Maximum-wait change | Pointwise 95% interval |
| --- | --- | ---: | --- | ---: | --- |
| 10 minus 5 | ±25% | +0.0470 | [-0.0215,0.1151] | +0.1596 | [-0.3773,0.6608] |
| 10 minus 5 | ±50% | +0.0406 | [-0.0744,0.1600] | +0.2159 | [-0.3600,0.7358] |
| 20 minus 5 | ±25% | +0.0097 | [-0.0906,0.1047] | +0.3963 | [-0.2863,1.0559] |
| 20 minus 5 | ±50% | +0.0611 | [-0.0708,0.1908] | +0.1870 | [-0.5383,0.8447] |

These intervals cross zero. That does **not** demonstrate equivalence, sufficiency of five draws, convergence, guaranteed narrowing or a universal staffing/forecast recommendation. The long-job metric and all three capacities are included in the complete report. Noise signs are coupled across severities/capacities and prefixes are nested, so rows are correlated. Independent repeat studies or a justified hierarchical design would be required for broader claims.

## Controls and scope

Four methods independently reconstruct workload-level contrast/bootstrap arithmetic, check exact nested source preservation and detached report configuration, reject changed/missing/duplicate workload/prefix/configuration/summary records, refuse invalid draw-count settings before scheduling, and run the real portable CLI with retained caller files and corrupted current/historical evidence. Failures print no success stdout and do not replace evidence. The first small-case count assertion was corrected from 36 to 21 after counting its 3-workload/one-amplitude sources; this did not change analysis or saved results.

Source scheduler/generator/bootstrap/RNG namespace and all historical reports/charts remain unchanged. New code/report/tests use original synthetic data and the profile MIT license. No new dependencies, upstream code, confidential company data or historical client-delivery claim. This is a finite draw-count sensitivity increment; operational validation, independent error calibration and justified inner/hierarchical uncertainty remain pending.


## Verified interval figure — 23 December

![All paired draw-count contrasts across three capacities and three wait metrics](estimate_draw_sensitivity.svg)

Use the existing optional plotting environment (the simulation/evaluator itself remains standard-library only):

```sh
python3 -m pip install -r experiments/maintenance/requirements-plot.txt
python3 experiments/maintenance/plot_estimate_draw_sensitivity.py --check
# Regenerate the SVG; optional PNG is only a local preview:
python3 experiments/maintenance/plot_estimate_draw_sensitivity.py --preview /tmp/draw-sensitivity.png
```

The plotter reruns all 6,570 scheduled scenarios via the actual evaluator, verifies the complete typed compact report and historical five-draw source, then draws all 12 paired count contrasts for all three metrics: 36 points/intervals across nine panels. No summary or unplotted workload row is trusted alone. Panels use different x scales; every panel includes a zero reference. Labels identify count 10/20 minus 5 and amplitude 25/50%; numeric labels are point estimates, not bounds.

Reported all-zero panels use a symmetric ±0.05-minute display axis with an explicit all-zero label, avoiding misleading tiny auto-scaled axes. No reported value is altered. Circles/squares distinguish amplitudes and blue/orange distinguish draw counts. Whiskers remain pointwise 95% bootstrap across 30 workload means; no pooling, equivalence, convergence, individual-job or operational forecast claim. The rows are correlated and not simultaneous bands.

`--check` compares regenerated SVG bytes and writes nothing. Without it, the fixed SVG is regenerated only after evidence validation; `--preview` optionally writes a PNG. Matplotlib 3.10.8 is the existing optional pin, not a new dependency. Three regression methods verify selected data against the full actual report, exact known contrast/interval and cohort coverage; real portable checking/caller preservation plus SVG interpretation labels; and changed unplotted workload evidence, historical source or SVG rejected without replacement/success stdout. Maintenance runtime, RNG/bootstrap, all JSON reports, historical figures and inference protocol remain unchanged.

For three technicians at ±50%, the already-recorded 20-minus-5 mean-wait contrast is +0.0601 minutes with pointwise interval [0.0205,0.1033], while long-job mean wait is −0.1265 with [-0.2262,−0.0356]; maximum wait is −0.1556 with [-0.8576,0.4921]. The figure exposes these mixed finite-count changes; correlated multiple comparisons and conditional synthetic noise prevent a universal accuracy/staffing conclusion.
