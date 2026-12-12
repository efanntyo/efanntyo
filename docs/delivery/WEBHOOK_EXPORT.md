# Verify the standalone webhook candidate

The weekly candidate already has runnable dispatch, memory/SQLite replay, loopback HTTP, opt-in bounded retries and read-only evidence/plan export. Before copying it to a new repository, verify that its commands work **without the rest of the portfolio checkout**.

## Isolated verification

From the profile repository root, with Git, Python 3.11+, Node24+ and npm:

```sh
python scripts/export_webhook_candidate.py --verify
```

The exporter reads the current **committed HEAD** through Git, not the working tree. It resolves the commit once, reads only regular tracked files below `experiments/webhook-failure/`, and includes the MIT license from the same commit. It creates a temporary standalone directory, installs locked development dependencies with `npm ci --ignore-scripts`, runs `npm run verify`, removes the temporary directory and prints a JSON summary. npm registry access is needed for compiler/types installation. Runtime demos need only bundled Node modules.

Uncommitted edits and untracked files are ignored and preserved. To select a specific committed source:

```sh
python scripts/export_webhook_candidate.py --ref 1680dd0adef46830d4bc2e38b961e7ef4d981469 --verify
```

The original lab README is replaced with a standalone quickstart linking the copied protocol documents. A root-level GitHub Actions workflow is generated with Node24, locked install and complete verification. Source, tests, lockfile and other lab documents are retained byte-for-byte. The original `private: true` npm package flag prevents accidental npm publication; it does not indicate a published or private GitHub repository.

## Retain an export for inspection

```sh
python scripts/export_webhook_candidate.py --output /tmp/webhook-candidate --verify
```

The destination must be **new** and its parent must exist. Existing files/directories/symlinks are refused. Creation uses an exclusive mkdir, not an overwrite or merge. Only regular source blobs are accepted; symlinks/executable modes and generated-path collisions are rejected before output creation. A failure while writing removes this process's newly created partial directory. A later verification failure leaves the explicit export for diagnosis; it can contain development dependencies. No hostile-filesystem/race or durable-publication guarantee is claimed. This exporter was validated on Linux; Windows export tooling was not tested.

Without `--verify`, `--output` performs export only; stdout explicitly reports `verified: false`. Never treat that as passed runtime tests. The default verification-only path removes temporary files on normal completion or exceptions; hard process termination is outside that cleanup guarantee. Subprocess errors/timeouts produce nonzero exit without a final export-success summary; individual earlier demo stages may already have printed their own results. Command output remains visible for diagnosis.

`EXPORT_MANIFEST.json` records source repository, resolved source SHA/prefix, the running generator's SHA-256 and hashes of every exported file except the manifest itself. Generated README/CI bytes are included in those hashes. The source SHA pins lab inputs; the generator comes from the running checkout, so reproduce the generator version too (the review links its implementation commit). The manifest establishes byte consistency, not authenticated provenance, review or signature. It does not track installed node_modules. Treat exported operator evidence and fixtures as synthetic only.

## Actual validation and scope

On11December2026, Node24.24.0/CPython3.12.16/Linux: committed source `1680dd0adef46830d4bc2e38b961e7ef4d981469` exported **54 files**, strict typecheck, **85 runtime tests and nine walkthroughs** passed from the separate directory, and temporary cleanup was verified. Six exporter regression methods exercise committed-vs-dirty/untracked boundaries, manifest hashes/retained license, existing output preservation, tracked symlink rejection, reserved-path collision, changed content/missing documentation targets and the real CLI from another directory with existing-output/invalid-ref failure controls. A new profile CI job performs both those tests and isolated full verification.

This completes an **extraction rehearsal**, not weekly delivery. No new repository/release is created by this command. The generated standalone workflow has not run on a standalone GitHub repository; current CI verifies the same commands in the export. Actual delivery still requires creating the target repository once, pushing the reviewed export, checking its default-branch CI and demo links, then updating the project index. Preserve all original ownership/license and source attribution.

Interrupted active events remain blocked. Quiescence/fencing, transactional application/stale-plan rejection, atomic audit and durable scheduling remain pending. A safe first delivery may expose the current lab with those limits prominently; it must not claim automatic interrupted-event recovery. Do not add a reservation-reset shortcut merely to meet the date. No public signed webhook service, exactly-once guarantee or historical client claim is made. The exporter/generator/tests are original Efanntyo work under the profile MIT license; no upstream implementation is adapted.

## 12 December delivery and verifier correction

The [standalone lab](https://github.com/efanntyo/webhook-failure-lab) is now published; [remote source/CI/clone evidence](../reviews/2026-12-12-webhook-delivery.md) establishes delivery. The historical rehearsal notes above remain dated; do not count another repository or rerun creation for the same target. Future lab source work belongs in the standalone repo; the profile incubator remains a preserved source snapshot.

Reverification of an export which already had development dependencies installed exposed a verifier defect: recursive Markdown scanning included node_modules documentation and rejected dependency-owned mailto/local links. The verifier now checks only Markdown files recorded in its own manifest. The new regression fails with the previous implementation and all **seven exporter regression methods pass** after the correction; installed/untracked dependency documentation is ignored while manifest-owned missing targets still fail. No dependency or lab runtime was changed.
