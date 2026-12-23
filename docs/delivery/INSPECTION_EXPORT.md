# Pinned inspection export rehearsal

Implemented **21 December 2026 (WIB)** for the existing 26 December candidate. This prepares a standalone package; it does not create a repository, establish its own CI result or increase the six-showcase count.

## Reproduce an immutable source

From the profile repository, with Git, Python 3.11+ and C++17 `g++`:

```sh
python3 scripts/export_inspection_candidate.py --ref 8ade9e063c96c8a493110d34ef884586a7660ccd --verify
```

The command reads candidate and LICENSE blobs from that commit rather than the working tree, creates an owned temporary export and runs its complete suite/commands. A different caller working directory is supported when using the exporter's absolute script path. To keep a reviewable package at a **new** path:

```sh
python3 scripts/export_inspection_candidate.py --ref 8ade9e063c96c8a493110d34ef884586a7660ccd --output /tmp/inspection-candidate-review --verify
```

Existing files, directories or symlinks are refused, not reused. Parent directories must already exist. Failed writes clean only the newly created output. A verification failure retains the created package for inspection; it is not a validated delivery. A failed command prints no success JSON. The tests and commands execute source code from the selected commit; choose a trusted source. The verifier is a consistency/build check, not an untrusted-code sandbox.

Actually observed locally at the pin above: **18 exported files**, **22 candidate methods** passed and all three complete command checks succeeded (original demo output, 459-case finite summary and verified six-panel SVG). [Example manifest](inspection-export-example.json) records the actual source and generator hashes. Those bytes identify the tested rehearsal, not a published standalone repo or a later source revision.

## Source, adaptation and validation boundary

Source: [profile commit 8ade9e0](https://github.com/efanntyo/efanntyo/commit/8ade9e063c96c8a493110d34ef884586a7660ccd), prefix `experiments/dimensional-inspection/`. Git ref resolution produces an exact full commit SHA. Only committed mode 100644 candidate/LICENSE blobs are accepted; symlinks, generated-name collisions, missing source/evidence/visual components and missing/nonregular licenses are rejected before creating output. Later commits, dirty working bytes and untracked files are excluded.

Runtime, tests, synthetic raster, saved JSON and SVG remain byte-identical. Markdown command paths/root wording are adapted; the original candidate README is retained as PROFILE_README.md, visibly describing historical incubation. Root README, CI and .gitignore are generated. Original root MIT license is retained exactly; no upstream implementation/model/data is introduced. This exporter builds on the profile's original MIT export approach, without changing the previous contract/webhook exporters.

EXPORT_MANIFEST.json records original candidate/license hashes, exported file hashes, source commit and actual generator hash. The source commit pins candidate/license input; the generator hash identifies the exporter bytes used (which can be uncommitted during local development). In a published checkout, use its exact commit to obtain the corresponding generator. Hashes are consistency references, not authenticated provenance or independent execution evidence.

Verification checks the on-disk manifest, every expected file's hash/type and local Markdown targets **before executing exported code**. It then runs all 22 methods and the actual demo, `evaluate.py --check` and `render_demo.py --check`, comparing complete stdout. Both evaluation/visual commands regenerate all 459 cases; a saved digest or SVG alone is insufficient. External links/fragments, arbitrary future source layouts and the whole file history are not validated. No throughput, real-world accuracy or universal image-space proof is claimed.

The generated workflow declares Python 3.11/3.12/3.13 on Ubuntu with a system C++ compiler. Local validation here is Python 3.12 / GCC 14.2.0; the profile rehearsal job runs 3.12. A generated matrix is **not** evidence that a standalone matrix ran. Actual standalone publication, its own successful SHA-matching CI, fresh remote demo/manifest verification and final source/license pin remain delivery requirements.

## Exporter regression controls

```sh
python3 -m unittest discover -s scripts -p test_export_inspection_candidate.py -v
```

Seven methods cover pinned/dirty/untracked/later-commit isolation; existing file/directory/symlink preservation; incomplete source/bad refs/generated collisions/tracked symlinks; missing/nonregular LICENSE; manifest/hash/doc-target/symlink corruption rejected before any code runs; cleanup of owned partial output without touching caller files; and real portable CLI verification/refused reuse.

The candidate's 22 methods remain separate from these seven exporter methods. Existing Gymflex/LMS/maintenance work and previously delivered repositories remain in their own tracks. Next: final delivery-source export and actual publication once on the existing 26 December track.


## 22 December expanded candidate rehearsal

The separate [pitch study](../../experiments/dimensional-inspection/CALIBRATION.md) adds four candidate files. An isolated local synthetic Git snapshot of the expanded candidate exported **22 files** and passed **25 methods** plus the existing complete demo/evaluation/visual commands. This is build/export evidence, not a standalone publication. The exporter regression now checks the exact 18/22-file and 22/25-method layouts according to whether the selected immutable snapshot includes the calibration study; old pinned rehearsal commands above remain valid. The final delivery still needs a fresh public source/license pin and its own successful CI/remote acceptance.


## 23 December chart package

The [verified pitch chart](../../experiments/dimensional-inspection/CALIBRATION.md#verified-interval-visualization--23-december) adds three candidate files. An isolated local synthetic Git snapshot exported 25 files and passed 28 candidate methods plus the original complete command checks. Export tests retain exact historical 18/22-file, 22/25-method layouts and recognize the chart package 25/28. This is a rehearsal, not a published standalone matrix; final immutable source/license pin and actual own CI/remote acceptance remain required.
