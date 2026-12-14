# Verify the compatibility boundary

Python 3.11+, standard library only, from a clone of this profile:

```sh
python experiments/api-contract-change/demo_scope.py
python -m unittest discover -s experiments/api-contract-change -v
```

The walkthrough locates scripts by their own path and launches the real checker and witness CLIs in a temporary working directory. It checks input bytes are unchanged. [Complete reproducible output](scope-demo-output.json).

## Fail closed before classification

Sixteen real CLI invocations cover four unsupported operation keys on **both old and new inputs**, using both CLIs:

| Unsupported key in our normalized format | Illustrative value |
| --- | --- |
| request_types | {"title": "string"} |
| response_enum | {"state": ["open", "closed"]} |
| response_additional_properties | false |
| response_status | 200 |

All must exit 1, emit a diagnostic on stderr and emit **no report** on stdout. These keys are synthetic negative controls, not accepted syntax or a new OpenAPI/JSON Schema adapter. One rejection must not be interpreted as a completed compatibility result. The checker rejects unknown fields; it does not interpret or validate these constraints.

## Why zero cannot approve a release

A separate tiny synthetic acceptance oracle changes the rule for title from a string to an integer. The payload `{"title":"synthetic"}` satisfies the old rule and fails the new rule. If an external conversion drops type information, both versions collapse to exactly the same flat required-field manifest. Both existing CLIs then correctly report zero **modeled** breaking findings, and the witness CLI emits no witnesses.

This is an executable lost-information counterexample, not an observed server failure or a full schema-validation result. Only the string/integer membership predicates are evaluated. It demonstrates that an incomplete projection can hide a breaking change even when our validator rejects unknown fields presented directly. Never discard unsupported constraints to make input acceptable, or infer full compatibility from exit 0/input hashes/absence of witnesses.

## Delivery decision

Retain the strict normalized manifest as the acceptance boundary for the first standalone lab. Types, enums, status/auth, closed objects, references/composition and full OpenAPI parsing remain unsupported. An adapter or expanded schema subset requires its own fail-closed coverage and pinned specification/dependencies before it can be accepted. This decision keeps the 19 December target runnable and honest; export/provenance rehearsal, standalone publication and its own CI are still pending. Original MIT work and synthetic data only.
