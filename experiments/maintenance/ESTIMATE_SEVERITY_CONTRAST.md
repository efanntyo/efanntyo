# Direct estimate-error severity contrast

Does changing the estimate amplitude from ±25% to ±50% change waiting time **on the same workloads and error draws**? The earlier [replicated study](ESTIMATE_REPLICATIONS.md) compares each amplitude with perfect estimates. This report answers the direct high-minus-low question, including its own paired interval.

## Run and verify

From the repository root, Python 3.11+ and the standard library are sufficient:

```bash
python3 experiments/maintenance/demo_estimate_severity_contrast.py
```

On Windows, use `py` instead of `python3`. An absolute script path works from another directory. The demo regenerates all 990 source scenarios, checks the complete saved replicated report and historical perfect controls, recomputes all direct contrasts, and checks the full saved contrast report before printing `checks_passed: true`. It does not trust a saved summary alone.

[Expected compact output](estimate_severity_contrast_demo.json) · [Full per-replicate/per-workload evidence](estimate_severity_contrast_results.json) · [Analysis source](estimate_severity_contrast.py).

To print the full regenerated report or run the focused tests:

```bash
python3 experiments/maintenance/estimate_severity_contrast.py
python3 -m unittest discover -s experiments/maintenance -p test_estimate_severity_contrast.py -v
```

## Pairing and uncertainty

The source is the unchanged 30-workload, three-capacity, five-error-replicate experiment. Both amplitudes use identical signs for each workload/replicate/job. Actual arrivals and repair durations remain fixed; only estimated dispatch priorities differ. The 60-minute aging override and simulator are unchanged.

For each workload and capacity, subtract the ±25% metric from the ±50% metric **within each matched error replicate**, then average those five differences. Bootstrap the resulting **30 workload means**, using 2,000 resamples and seed 20261130. Do not pool 150 error draws as independent workloads or subtract the endpoints of the two perfect-control intervals. The report retains every replicate difference, workload mean, workload hash and a canonical SHA-256 of the entire regenerated source report.

Metrics inherit the source precision (all-arrival mean wait rounded to 0.01 minutes; maximum/long-job mean to 0.0001). Subtract stored scenario values before final aggregate rounding to four decimals. In particular, subtracting the two *displayed rounded* means would give 0.8802 rather than the correctly computed direct mean 0.8801.

## Two-technician result

All values below are ±50% minus ±25%, in minutes. A positive change means more waiting.

| Metric | Mean paired difference | Pointwise 95% percentile bootstrap interval |
| --- | --- | --- |
| All-arrival mean wait | +0.8801 | [0.6981, 1.0816] |
| Seed-level maximum wait | +0.4312 | [-0.3351, 1.2256] |
| Long-job mean wait | -1.5653 | [-2.1519, -1.0699] |

Under these synthetic settings, the higher amplitude raises all-arrival mean wait while reducing long-job mean wait. Its maximum-wait difference is uncertain across workloads: that interval includes zero. This is a scheduling trade-off; it does not mean worse estimates improve overall service. See the full report for one/three-technician results.

## Scope and contribution

This is original analysis over Efanntyo's synthetic lab, not client data or an upstream adaptation. It adds a missing direct comparison, reproducible evidence and a portable verification path. No original scheduler, workload generator, earlier report or chart is changed.

Intervals describe variability across these synthetic workloads **conditional on five fixed paired error draws**. They are pointwise, not simultaneous bounds, individual-job ranges, a nested bootstrap over estimation errors, or uncertainty calibrated against real maintenance observations. More inner draws and a justified hierarchical protocol remain future work; no operational forecast, optimal capacity/policy or universal severity effect is claimed.

The four new test methods cover hand-calculated unequal within-workload spread, independent real-scenario arithmetic, broken pair/workload/finite-metric rejection, saved value/type corruption and a real subprocess demo from another working directory.

## Verified visualization

![Direct paired severity differences for one, two and three technicians, with pointwise workload-bootstrap intervals](estimate_severity_contrast.svg)

Each row is a technician count; the three panels show all-arrival mean wait, the seed-level maximum wait and long-job mean wait. Points and whiskers come directly from the verified contrast report. Dashed zero lines make direction visible: the maximum-wait intervals for two and three technicians include zero. Panels deliberately use different scales, so compare numeric values rather than apparent line lengths across panels. The exact zero maximum-wait contrast for one technician belongs to these workloads; it is not a general invariant of error-sensitive scheduling.

The plot is optional. The simulation and compact demo remain standard-library only. To reproduce/check the SVG from the repository root:

```bash
python3 -m pip install -r experiments/maintenance/requirements-plot.txt
python3 experiments/maintenance/plot_estimate_severity_contrast.py --check
```

Use a virtual environment for the optional installation. The pinned Matplotlib version is 3.10.8. The check command works from another directory via an absolute script path, writes nothing and exits nonzero if the source report, direct contrast report or SVG differs. It first regenerates all 990 scenarios and historical perfect controls, then the full contrast report, before rendering and comparing deterministic SVG bytes. It does not validate a figure against a trusted summary alone.

Run without `--check` to regenerate the SVG, or add `--preview /tmp/severity.png` to generate a local PNG for inspection. `--check` and `--preview` cannot be combined. The three new chart tests check exact selected report rows, labels/numeric values, a real portable check and independent corruption of the source report, contrast report and SVG. These are added to the existing suite; prior plots and measurements are retained.
