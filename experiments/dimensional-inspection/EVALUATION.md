# Finite synthetic measurement evaluation

Implemented 20 December 2026 (WIB). This extends the [existing C++ candidate](README.md); it does not add a separate repository or change the measurement algorithm.

## Reproduce

From the profile repository root, with Python 3.11+ and a C++17 `g++` compiler:

```sh
python3 experiments/dimensional-inspection/evaluate.py --check
python3 experiments/dimensional-inspection/evaluate.py --trace
python3 -m unittest discover -s experiments/dimensional-inspection -v
```

`--check` compiles in a fresh owned temporary directory, executes every real CLI case, validates each complete response and input preservation, then compares the entire saved [summary](evaluation-output.json). It never replaces the summary. Any incorrect measurement, exit, invalid-input output or summary difference fails before success stdout. `--trace` emits all 459 case records, including construction ID, exact decimal CLI arguments, input SHA-256, expected/actual exit and expected/actual report. No filesystem artifact is created outside the temporary directory. Use an absolute script path from another working directory. The prior three-case `demo.py` and its saved output remain unchanged.

## Construction and independent arithmetic oracle

Canvas: 16×14 cells; foreground is an original synthetic filled rectangle. Widths 1/2/4/7 and heights 1/3/5 give 12 sizes; origins (1,1), (3,2), (7,6) cover three translations; pitches 1/4, 1/2 and 2 mm/cell give **108 geometry/calibration combinations**. Each fixture is constructed by coordinate membership. Expected physical dimensions come directly from the requested width/height multiplied by a rational pitch, **without reusing or implementing the C++ bounding-box scan**.

For every combination, four gates are checked: nominal/zero tolerance, both dimensions on the inclusive half-pitch boundary, X outside tolerance and Y outside tolerance. Fractions are used for construction/oracle arithmetic; the selected pitches and half-pitch offsets are exactly representable in binary floating point. The compiled runtime receives ordinary decimal arguments. Pixel dimensions must be integers, tolerance decisions booleans, calibrated dimensions finite numbers; extra/missing keys, incorrect values and bool-as-number substitutions fail validation.

Nine reject fixtures (empty, each of four borders, isolated noise, hole, separate objects and a diamond) run at all three pitches. Their expected result is exit 2 with generic stderr and no measurement JSON. These cases exercise the declared silhouette acceptance contract, not a general rotation or defect detector.

## Observed results

| Check | Observed |
| --- | ---: |
| Geometry/calibration combinations | 108 |
| Measured CLI calls | 432 |
| Inside tolerance, exit 0 | 216 |
| Outside tolerance, exit 1 | 216 |
| Rejected fixture calls, exit 2 | 27 |
| Total process cases with checked outputs | 459 |
| Maximum absolute X/Y error against construction oracle | 0 mm |
| Input preservation | All 459 unchanged |

The saved summary contains per-category counts, the complete finite parameter domain and a SHA-256 of the ordered full trace. Regeneration checks every case rather than merely trusting a digest. The hash is a consistency reference, not authenticated external execution evidence. `--trace` makes every contributing record inspectable. No timings are measured.

Five evaluator methods supplement the earlier 13 CLI methods (18 CLI/evaluator methods, plus the four visual methods below). They verify complete portable output/caller-file preservation, full trace coverage, unchanged damaged/type-coerced saved evidence, strict report controls and three separately compiled runtime mutants: off-by-one X extent, always-success exit and disabled rectangle-shape guard. Each mutant must compile and then fail the evaluator, with no success stdout. A compiler error alone does not count as a detected behavioral mutant.

## Limits and ownership

This is a same-author finite construction-based evaluation. Separate arithmetic/implementation reduces common-mode mistakes; it is not independent human judgment or an exhaustive image-space proof. Zero error applies only to these exact binary rasters/pitches; it is not subpixel, camera-calibration, noise-robustness or factory accuracy evidence. Reject fixtures are a small explicit set, not a rejection-rate estimate. A 90-degree rectangle or artifact that rasterizes as a filled rectangle can still be accepted, as the quickstart explains. No confidence intervals or real-world performance claims are inferred from deterministic cases.

All evaluator, harness and fixtures are original synthetic Efanntyo work under the root MIT license. Python standard library and a system C++ compiler are the only requirements; no third-party image/model/data or upstream implementation is copied. Existing CV/client history and previous maintenance/retrieval results are unchanged.

Next: use the [pinned export rehearsal](https://github.com/efanntyo/efanntyo/blob/main/docs/delivery/INSPECTION_EXPORT.md), then complete the existing 26 December standalone publication/own-CI milestone. Continue Gymflex/LMS/maintenance in their existing tracks; six delivered showcases remain.

## Verified visual walkthrough

![Six exact synthetic rasters and observed CLI outcomes](inspection_demo.svg)

Run from the repository root:

```sh
python3 experiments/dimensional-inspection/render_demo.py --check
```

The script compiles the actual C++ source, regenerates and checks all 459 process cases, compares the complete historical summary, then draws six selected input rasters with their observed reports/exits. `--check` also compares the entire generated SVG to the saved bytes without overwriting either evidence or image. To inspect generated SVG source, run without `--check`; stdout contains the complete SVG only after validation succeeds. Both modes work with an absolute script path from another current directory and use owned temporary build/fixture files.

Each blue cell is one foreground sample, not an artist's outline. All 224 foreground/background cell positions in each of the six panels are retained on a shared cell scale. Selected input hashes and actual arguments bind the raster to the verified trace; labels show measured X/Y, supplied nominal dimensions, inclusive tolerance and real exit code. The four rectangular examples share the same measurement but have different acceptance parameters. The hole and diamond produce exit 2 and **no dimensions**, so no bounding-box measurement is invented for rejected input. Color is accompanied by text and exit labels.

Four new methods verify every cell's position/value/color, case IDs and visible outcomes; complete portable checking/caller preservation; corrupt SVG or summary rejection without replacement or success stdout; and selected hash/exit/argument/measurement mismatch rejection. At that visual increment the lab contained **22 methods**; the later calibration study brings it to 25. The saved midday summary, original C++ runtime and original three-case demo remain unchanged. SVG geometry/text are deterministic; exact font rasterization can vary between viewers. No browser, plotting/image package, GPU or new runtime dependency is required.

This is a visual explanation of the existing finite acceptance protocol, not new performance or accuracy evidence. The same-author/synthetic/axis-aligned limitations above still apply. Source, SVG and harness are original MIT-licensed portfolio work; no upstream image/data/model copied.


## Separate calibration sensitivity study

[Four scenarios and 12 checked CLI cases](CALIBRATION.md) explore a synthetic pitch interval with exact ideal-model bounds. This does not alter the 459-case geometry protocol, saved result or visual. Physical camera uncertainty remains unmeasured.
