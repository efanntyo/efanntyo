# API Contract Change Lab — candidate incubation

Original Python standard-library demonstration under the profile MIT license. Target standalone delivery: **19 December 2026**. This is runnable incubation, not a sixth delivered repository or a production compatibility engine.

## Run

Python 3.11+, no packages, network service or API keys:

```sh
python experiments/api-contract-change/demo.py
python -m unittest discover -s experiments/api-contract-change -v
```

The demo starts the real checker twice from a temporary working directory, checks exit codes and directional findings, then prints `checks_passed: true`. [Actual output](demo-output.json) includes raw input SHA-256 hashes. Inputs are never rewritten. The checker can also be used directly:

```sh
python experiments/api-contract-change/contract_diff.py experiments/api-contract-change/fixtures/old.json experiments/api-contract-change/fixtures/breaking.json
# Exit 2, JSON report with three modeled breaking changes.
python experiments/api-contract-change/contract_diff.py experiments/api-contract-change/fixtures/old.json experiments/api-contract-change/fixtures/additive.json
# Exit 0, no modeled breaking change; inspect informational findings too.
```

Exit 1 means invalid input or file error, with stderr and no report stdout. Normal argparse usage errors use its conventional exit code 2; a modeled-change report is present only when contract checking completed. Do not infer a completed check from the exit code alone.

## Explicit format and policy

This first increment consumes **our own normalized manifest**, not OpenAPI/JSON Schema. Unknown keys/features are rejected. Each document has exactly integer `schema_version: 1` and `operations`, a list of operations containing exactly `method`, `path`, `request_required`, `response_required`. Method is uppercase GET/POST/PUT/PATCH/DELETE/HEAD/OPTIONS. Paths are literal keys (including braces if supplied), not URLs, templates resolved against a server, normalized routes or filesystem paths. Required names are unique flat identifiers, not nested paths. Duplicate method/path entries and raw JSON keys fail. Empty operation lists are valid.

`request_required` means fields a server requires in a flat request object; `response_required` means fields the server guarantees in a flat response object. This policy assumes an existing client can omit non-required request fields and **allows additional response fields**. Under those assumptions:

| Change from old to new | Modeled result |
| --- | --- |
| Remove an existing method/path | Breaking for an existing caller |
| Add a request requirement | Breaking for an old request that omits it |
| Remove a response guarantee | Breaking for an old consumer expecting it |
| Add a method/path, relax a request requirement, add a response guarantee | Informational under this policy |

Reports say `modeled_breaking_count`, never “fully compatible”. Zero does **not** establish runtime compatibility. Types, values/enums, status codes, headers, query/path parameters, authentication, closed objects, references/composition, webhooks, transport and latency are unmodeled. Renaming a literal route is removal plus addition. Do not hand-normalize a real API and silently discard constraints, then use this as a release approval.

The synthetic ticket example exposes three failures: an endpoint disappears, a request needs a new owner, and a response no longer guarantees state. The additive case relaxes title, guarantees created, and adds health. This is change detection and explanatory gate behavior, not another booking API, webhook delivery engine or CSV data validator.

## Validation and next milestones

The initial nine test methods cover directional rules, operation removal/addition, deterministic ordering/empty contracts, fail-closed unknown/schema/container/field handling, invalid later operations on either side, input preservation, real invalid-file/duplicate-JSON CLI paths and portable demo/hash/status evidence. Both complete documents are validated before comparison; no partial report is emitted after malformed input.

Concrete witness payloads and executable consumer/scope negative controls are now implemented. Retain the strict normalized format for the first delivery; full schema/OpenAPI support remains unsupported. Before standalone delivery: preserve license/source notes, rehearse export, publish once and verify its own default-branch CI. A future OpenAPI adapter must reject unsupported constraints and pin its specification/dependencies; none exists now. All data is synthetic and this is new portfolio work, not client history. See [selection sources](SOURCES.md).

## Field-presence explanations — 14 December midday

[Run the witness walkthrough](WITNESSES.md): `python experiments/api-contract-change/demo_witnesses.py` from the repository root. A separate CLI adds concrete presence-only counterexamples for modeled breaking findings while preserving the original checker/output. Six more methods bring the suite to 15. Placeholder values do not establish type/runtime validity, and zero findings remains no full compatibility claim.

## Executable scope controls — 14 December evening

[Boundary walkthrough](SCOPE.md): `python experiments/api-contract-change/demo_scope.py`. Sixteen real rejection invocations plus a lossy-type-projection control explain why zero findings cannot approve a release. Three added methods bring the candidate suite to 18. Both earlier CLI/demo snapshots remain unchanged.

## 17 December verification repair

The [strict report-type regression](WITNESSES.md#strict-classification-report-types--17-december-repair) closes Python boolean/integer/float coercion in the logical verifier. The candidate now has 20 test methods; its three previous demo outputs remain identical. Export a post-fix source commit for delivery.

## 18 December finite-domain evaluation

[Run the enumerated policy check](FINITE_DOMAIN.md): `python experiments/api-contract-change/finite_domain.py` recomputes 4,225 old/new contract pairs and verifies 6,208 presence-only breaking witnesses against independently enumerated accepted payloads. Three added methods bring the candidate to 23; earlier checker/verifier/demo bytes remain unchanged. Deliberately wrong classifications/witnesses and corrupted saved evidence are rejected. This is exhaustive only for the documented three-field, fixed-operation universe; it is not full API compatibility proof. The export rehearsal now includes this fourth self-checking command before standalone delivery.
