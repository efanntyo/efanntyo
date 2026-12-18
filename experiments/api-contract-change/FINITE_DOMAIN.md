# Finite-domain policy evaluation

Verify the modeled required-field rules against an independent enumeration of accepted payload field sets:

```sh
python experiments/api-contract-change/finite_domain.py
```

Python 3.11+, standard library only; no network, packages or credentials. Absolute script paths work from another directory. The command recomputes the entire finite universe, checks the saved report and prints `checks_passed: true` only after both succeed. A mismatch exits 1, writes diagnostic stderr, emits no report stdout and does not rewrite evidence. [Expected output](finite-domain-output.json) · [Source](finite_domain.py).

## What is enumerated

The field universe is exactly `a`, `b`, `c`, giving eight possible payload field sets. Each present operation has any of eight required-request sets and eight guaranteed-response sets (64 shapes); an absent operation gives a 65th shape. All **65 × 65 = 4,225 old/new pairs** are checked at fixed `POST /probe`. Payload values remain unmodeled.

The oracle filters the eight payload sets using ordinary membership: a payload is admitted when it contains every required field. It derives request findings from what old/new servers admit and response findings from what old/new guarantees allow. It does **not** call the checker's `validate()` or implement its set-difference comparison. Findings, exact breaking flags/counts and every generated breaking witness must agree with these enumerated semantics. Witness payloads are checked separately for their direction, omitted finding field and exact presence claims. No benchmark speed or general theorem is claimed.

| Observed result | Count |
| --- | --- |
| Contract pairs checked | 4,225 |
| Pairs with modeled breaking changes | 3,431 |
| Pairs without modeled breaking changes | 794 |
| Breaking witnesses checked | 6,208 |
| Operation additions / removals | 64 / 64 |
| Each request-added/request-removed/response-added/response-removed finding category | 3,072 |

These are enumerated cases/findings, **not test-method counts or real API usage**. The candidate has 23 test methods. The evidence SHA-256 hashes the ordered old/new documents, expected findings and actual witnesses across all cases. The compact report stores totals and the hash; the deterministic evaluator regenerates the full sequence rather than committing thousands of repetitive rows. It is a content fingerprint, not authenticated provenance.

The nonbreaking-pair total also has a closed-form control: `3^6 + 64 + 1 = 794` (shared-operation request/response subset relations, added operations, both absent). Direction inversion, omitted findings, boolean-as-count and deliberately false operation/field witnesses are rejected by tests. A real CLI test also alters saved evidence and checks failure without rewriting it.

## Limits and delivery boundary

This is exhaustive **only inside the stated three-field, single fixed-operation presence universe** under the existing open-response-consumer policy. It does not validate arbitrary names/routing, malformed-input acceptance, types/values/enums, closed objects, status/auth, references/composition, full OpenAPI, runtime behavior or release safety. Existing targeted parser/CLI/multi-operation tests remain necessary. Zero findings remains no release approval.

The checker, logical verifier and three earlier demo outputs are unchanged. This is original synthetic evaluation of Efanntyo's existing candidate, not upstream code or historical client delivery. The exporter includes the new evidence and runs it in isolation when present, while retaining support for historical source refs that predate it. Standalone publication and its own Python matrix remain the separate 19 December milestone; the delivered showcase count remains five.
