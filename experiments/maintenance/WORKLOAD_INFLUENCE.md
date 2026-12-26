# Leave-one-workload influence — 26 December 2026

This original synthetic diagnostic asks how much the finite [stream/count study](STREAM_COUNT_STUDY.md) mean changes when one workload is omitted. It does not introduce another scheduling policy, random stream or workload. For each metric, take the existing four stream-specific 20-minus-5-draw contrasts, average them **within each workload**, and recompute the mean after removing each of the 30 workloads in turn. Each reduced mean uses 29 workload units. The 120 stream/workload rows are not treated as independent observations.

## Reproduce

From the profile root, Python 3.11+; no additional packages:

```sh
python3 experiments/maintenance/workload_influence.py --check
python3 experiments/maintenance/workload_influence.py
python3 -m unittest discover -s experiments/maintenance -p test_workload_influence.py -v
```

The first command regenerates the full 3,240-scheduled-scenario study, compares its complete typed digest with saved study evidence, recomputes every omission and compares the complete saved [influence report](workload_influence_results.json). It prints:

```text
Verified 30 leave-one-workload omissions per metric against regenerated 3240-scenario study; ranges are descriptive.
```

The second command prints the full deterministic JSON report, including source report digest, all 90 omission records, omitted seed, remaining workload count and change from the full mean. Commands work from another cwd using an absolute script path, create no output directory and do not overwrite saved evidence or caller files. The same 2-technician, ±50%-error, four-selected-stream, 30-workload configuration is retained; the 2,430 distinct scheduled configurations are not 2,430 inference units. Historical 990-scenario checks remain in the existing study verifier/CI rather than being newly implemented here.

## Actual finite-cohort results

All numbers are minutes; displayed values rounded to six decimals. Full precision is in JSON.

| Metric | Full workload mean | Range of 29-workload means | Largest absolute change | Omitted seed giving largest change |
| --- | ---: | --- | ---: | ---: |
| Mean wait | +0.034033 | [+0.023526, +0.042621] | 0.010507 | 9 |
| Maximum wait | -0.088384 | [-0.126468, -0.011145] | 0.077239 | 22 |
| Long-job mean wait | -0.073729 | [-0.102834, -0.048713] | 0.029106 | 29 |

Seed 22 has the largest influence on the maximum-wait contrast in this cohort: omitting it moves the mean closest to zero. Every single-workload omission retains each metric's original sign in this finite cohort. **That does not imply a population effect or adequate draw count**: the existing conditional bootstrap intervals cross zero. These min/max ranges are descriptive sensitivity ranges, not confidence/prediction intervals, jackknife standard errors, independent replications or convergence tests. No multiple-deletion, unseen-workload, stream-independence or physical maintenance-performance guarantee follows. Selecting more streams/workloads or an adequacy target remains separate work.

## Checks and ownership

The analysis verifies ordered workload/stream identities, workload denominator, finite numeric stream changes and exact reconstruction of each within-workload mean. Tied influence selects the first configured workload. It does not independently establish the truth of arbitrary supplied source traces; the CLI regenerates the actual study and checks its full saved digest first.

Three added unittest methods cover hand-calculated means/ranges/influence and retained inputs, invalid identities/nonfinite data/aggregate drift, and actual portable CLI success followed by corrupt saved diagnostic/source rejection with no success output or file overwrite. Existing source generator/scheduler/RNG/bootstrap, study JSON and figures are unchanged. Root MIT applies; no third-party data/code adaptation or historical-client claim. Current maintenance discovery is 134 methods with optional plotting; this run executes the three new and four existing stream/count methods locally, with complete discovery and the new `--check` in remote CI.
