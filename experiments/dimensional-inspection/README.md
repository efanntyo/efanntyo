# Synthetic Dimensional Inspection — runnable candidate

Original C++17 CPU-only image-measurement lab, incubated **20 December 2026 (WIB)** for the existing **26 December** standalone delivery target. This is implemented incubation, not a seventh delivered repository, factory accuracy evidence or historical client work. Root MIT license applies to all original source, fixtures and tests.

![Six synthetic rasters with verified C++ measurement, tolerance and rejection outcomes](inspection_demo.svg)

The [verified visual walkthrough](EVALUATION.md#verified-visual-walkthrough) makes the difference between a measured tolerance failure and an unsupported silhouette visible. Its generator reruns all 459 CLI cases before checking the saved SVG; no image package is required.

## Quickstart

Linux with `g++` (C++17) and Python 3.11+; no Python packages, image libraries, model weights, registry access, camera or GPU required. Run from the profile repository root:

```sh
python3 experiments/dimensional-inspection/demo.py
python3 -m unittest discover -s experiments/dimensional-inspection -v
python3 experiments/dimensional-inspection/render_demo.py --check
```

The demo compiles in an owned temporary directory, calls the actual CLI three times, checks complete reports/exit codes and leaves the fixture unchanged. It works from another current directory with an absolute script path. Compare complete stdout with [demo-output.json](demo-output.json).

For direct use:

```sh
g++ -std=c++17 -Wall -Wextra -Werror -pedantic -O2 experiments/dimensional-inspection/inspect.cpp -o /tmp/inspect
/tmp/inspect experiments/dimensional-inspection/rectangle.pgm 0.5 2 1.5 0
```

Arguments: image, millimetres per pixel, expected X/Y extents in mm, symmetric absolute tolerance in mm. The sample's four-by-three foreground cells produce:

```json
{"x_pixels":4,"y_pixels":3,"x_mm":2,"y_mm":1.5,"within_tolerance":true}
```

Exit **0**: both dimensions within inclusive tolerance; **1**: valid measured rectangle outside tolerance (still emits the measurement); **2**: invalid input or unsupported silhouette (generic stderr, no success JSON). Parameters must be finite; pitch/expected extents positive, tolerance nonnegative. Arithmetic overflow/underflow producing zero dimensions is rejected. Decisions use binary floating point without an added epsilon; decimal values near a tolerance boundary may round. The exact boundary controls use binary-exact calibration.

## Explicit acceptance boundary

Only ASCII PGM **P2**, maxval **1**, foreground **1**, background **0**, dimensions 3..1000 each, regular files <=8 MiB, exactly width×height samples and comments/whitespace afterward. Foreground must completely fill a single axis-aligned bounding rectangle, separated from every image edge. Every foreground sample is counted; inclusive cell extent is `max-min+1`, then multiplied by supplied pitch. No thresholding, smoothing, connected-component selection or silently discarded outlier.

Rotated/nonrectangular silhouettes, holes, separate objects and isolated noise are rejected when they violate that exact raster shape; border-touching images are rejected as possibly clipped. A 90-degree rectangle can still be accepted, with X/Y axes swapped; a low-resolution rotation/noise that happens to rasterize as a filled rectangle cannot be distinguished. Interior objects merged into a filled rectangle are likewise indistinguishable. These are acceptance checks, not a rotation detector, general segmentation or manufacturing metrology.

The original 13 CLI test methods execute a freshly compiled binary against calibrated extents, translation/scale, both-axis inclusive gates, empty/four-border cases, nonrectangular rotation/noise/hole/multiple-object cases, malformed/extra/truncated rasters, invalid/overflowing numbers, missing file/arguments and caller/fixture preservation. No throughput or real-world accuracy claim.

## Selection, rights and next milestone

Checked 20 December (WIB): official [OpenCV 5.1.0](https://github.com/opencv/opencv/releases/tag/5.1.0), published 6 November, provides current ecosystem release context. [OpenCV PR 31804](https://github.com/opencv/opencv/pull/31804), created 20 December 00:08:27 UTC, proposes geometry/shape validation; it is open, not an accepted result or independently reproduced benchmark here. These are engineering-activity signals, not verified Trending, star growth or demand. No OpenCV source, algorithm code, prose, model or dataset is adapted, and OpenCV is not a dependency. Fixtures are generated original synthetic geometry; no unresolved external dataset rights.

C++/vision and dimensional acceptance fit the documented research/electrical/manufacturing background and add a visual domain distinct from CSV, contracts, booking and webhooks. [Qdrant v1.20.4](https://github.com/qdrant/qdrant/releases/tag/v1.20.4) (15 December) supports retrieval engineering context, but that work belongs in LMS. [oasdiff v1.46.0](https://github.com/oasdiff/oasdiff/releases/tag/v1.46.0) (16 December) supports API/report work already delivered in the contract lab; a new variant would duplicate it.

The [finite construction-based evaluation](EVALUATION.md) now checks 459 real process cases across 108 geometry/calibration combinations, with a replayable full trace and five evaluator regression methods, four visual controls and three calibration controls and three calibration-visual controls (28 total methods). A [pinned standalone export rehearsal](https://github.com/efanntyo/efanntyo/blob/main/docs/delivery/INSPECTION_EXPORT.md) now preserves source/license and validates an isolated root quickstart. Standalone publication, fresh remote verification and its own successful CI at the actual SHA remain pending. Real images, physical calibration uncertainty, perspective, subpixel edges and arbitrary angles remain out of scope until independently evaluated. Maintain Gymflex/LMS/maintenance in their existing tracks.

A separate [synthetic pitch-sensitivity study](CALIBRATION.md) now checks 12 actual CLI cases and exact ideal-model pitch intervals, exposing both nominal-pass and nominal-fail sensitivity. This is not measured physical calibration uncertainty.

The pitch study now has a [verified four-panel interval chart](CALIBRATION.md#verified-interval-visualization--23-december). Run `python3 experiments/dimensional-inspection/render_calibration.py --check` from the profile root to regenerate real CLI evidence before checking saved SVG bytes.
