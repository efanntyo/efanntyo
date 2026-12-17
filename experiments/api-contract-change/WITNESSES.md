# Field-presence witnesses

Python 3.11+, standard library only, from the repository root:

```sh
python experiments/api-contract-change/demo_witnesses.py
python -m unittest discover -s experiments/api-contract-change -v
```

[Actual full demo output](witness-demo-output.json) · [Manifest assumptions and limits](README.md)

The real subprocess demo runs both fixtures from a temporary working directory and checks statuses, coverage and concrete payloads. To inspect a single explanation:

```sh
python experiments/api-contract-change/explain.py experiments/api-contract-change/fixtures/old.json experiments/api-contract-change/fixtures/breaking.json
# Exit 2 with the classification report and ordered witnesses.
```

The additive fixture exits 0 with an empty witness list. Invalid manifest/file/JSON input exits 1 with stderr and no report stdout. Standard argparse usage errors still use exit 2; inspect report presence rather than treating every exit 2 as a completed check. The original `contract_diff.py`, demo and snapshot remain unchanged.

## Concrete examples

| Modeled finding | Witness | Field-presence result |
| --- | --- | --- |
| Removed GET /tickets/{id} | Old operation exists; new operation absent | No request body or synthetic HTTP response is invented. |
| POST /tickets now requires owner | `{"title":"synthetic"}` | Satisfies old request requirements; misses new owner requirement. |
| POST /tickets stops guaranteeing state | `{"id":"synthetic"}` | Satisfies new response guarantees; misses the previously guaranteed state field. |

Every modeled breaking finding gets one ordered witness linked by finding_index. Informational changes get none; an empty witness list is not a runtime compatibility certificate. If several new fields are required, a minimal old request can witness more than one finding; coverage remains explicit per finding.

Values such as `"synthetic"` are **placeholders**. The model checks flat key presence only: it does not establish field types, values, status codes, headers, authentication, closed-object behavior or validity against a real API/OpenAPI schema. Additional fields are allowed under the manifest's open-consumer assumptions. This is a logical counterexample within that model, not a replay against a service.

## Verification and negative controls

From the candidate directory (or with it on your Python path), `explain(old, new)` builds the explanation and calls `verify(old, new, result)` before returning. Verification recomputes the classification using the original checker, requires one ordered witness for every modeled breaking finding, and calculates missing fields directly from each payload and the validated manifests. It rejects a payload that is no longer a counterexample, mismatched claims/direction, missing witnesses and invalid witness versions/indices. It does not authenticate provenance or independently validate the base classification policy. CLI input hashes identify raw files; the logical verifier is not a signature/hash attestation service.

Six added test methods cover request/response directions, operation-presence proof, additive and multi-field cases, changed payload/claim/direction/index/coverage controls and real portable CLI output plus invalid-manifest failure. All fifteen tests pass locally; old inputs/default report remain byte-identical. CI also compares the new complete witness demo output. No upstream implementation or confidential data used; original work under the root MIT license.

Next: broaden negative controls for explicitly unmodeled constraints and decide the delivery's bounded schema/normalization contract before export. Full OpenAPI support and standalone repository delivery are still pending.

## Strict classification report types — 17 December repair

The verifier recomputes the base report and compares its complete JSON-shaped structure with **type-sensitive** equality. Python normally considers True equal to 1, False equal to 0, and 3.0 equal to 3. The earlier report equality therefore accepted a forged policy_version:true, modeled_breaking_count:3.0 or integer/float finding flags even though the checker emits integer versions/counts and boolean flags. Direct verify() calls reproduced this; generated CLI output itself was correctly typed.

Two new methods cover seven pre-fix accepted substitutions (seven failing subtests on unchanged source), plus valid JSON round trips/dictionary reordering and a correctly typed wrong-value control. The full candidate suite now has 20 methods; all three previous CLI snapshots remain byte-identical. Dictionary key order is irrelevant; array order and exact expected values/types remain required. Witness logic, payload assumptions, hashes and statuses are unchanged. This is not authenticated provenance or full OpenAPI/runtime validation.

Run `python -m unittest discover -s experiments/api-contract-change -p test_report_types.py -v` from the profile root, or `python -m unittest -v test_report_types` inside the standalone export. Use a post-fix source commit for delivery; the older bfd312b rehearsal pin predates this repair.
