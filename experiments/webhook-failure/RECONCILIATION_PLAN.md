# Read-only interrupted-event reconciliation planning

## Run the evidence walkthrough

Node24, from this lab directory:

```sh
npm run demo:reconcile-plan
npm ci --ignore-scripts
npm run verify
```

The demo needs only bundled Node modules; the install supports strict compiler/type verification. It starts the existing interruption fixture in a real child process, requires exit23 and actual synthetic counter/database artifacts, then reviews a handler with an effect but no success receipt. No existing files or external service are needed. Temporary files are removed even if validation fails.

[Exact expected JSON](demo-reconcile-plan-output.json). Before reviewing evidence, `unknown` produces `blocked_unknown`. After the synthetic counter confirms notification occurred, the plan proposes completed IDs `[audit:v1, notify:v1]` and no replayable handler. **Persisted receipts remain `[audit:v1]`; the event remains reserved, replay throws ReplayBusy, callbacks stay zero and database bytes remain unchanged.** This is a runnable planning feature, not completed reconciliation or a reservation-reset tool.

## API

`planReconciliation(path, eventId, request)` in `src/reconcile-plan.mts` opens an existing recognized schema1 database read-only and reads a coherent row inside a read transaction. It does not create/init/migrate a file, write a receipt, execute a callback or release a reservation.

The request contains:

```js
{
  actor: 'synthetic-reviewer',
  note: 'Read isolated synthetic counter after child exit23',
  observations: [{
    handlerId: 'notify:v1',
    decision: 'confirmed_completed',
    evidence: 'Temporary effects.json shows notify=1 after child exit23',
  }],
}
```

Use the self-contained demo to obtain the matching existing database; this object alone is an API example, not proof of a live system's effects. Actor/note/evidence are **operator assertions**, not authenticated identity, verified human approval or automatic side-effect detection. Use synthetic references and avoid confidential payloads in notes.

| Pending-handler decision | Plan output | Meaning |
| --- | --- | --- |
| `confirmed_completed` | Add to `proposedCompleted` | Operator asserts an effect is complete despite missing receipt |
| `confirmed_not_completed` | Add to `replayable` | Operator asserts another execution is appropriate |
| `unknown` | Add to `unresolved`; status `blocked_unknown` | Evidence is insufficient; no automatic inference |

Exactly one observation is required for **every pending handler**. Missing/duplicate/foreign IDs and observations targeting already completed handlers are rejected. Evidence must be nonempty even for unknown decisions, e.g. an explanation that an external record is not yet checked. Existing completed receipt IDs cannot be removed or reclassified. Returned lists/observations are frozen and follow the original handler-plan order, independently of input observation order.

All fields require nonempty strings without outer whitespace. Path limit4096 characters, event/observation-handler IDs512, actor128, note/evidence2048 (JavaScript string length). Sparse observation arrays and invalid decisions fail. Only reserved rows with valid receipt/ownership state and canonical writer-created event identity/handler plan are supported. Missing/settled events, missing files, unrecognized versions or malformed stored identity are refused. Shared row validation keeps the older inspector's behavior consistent.

## State binding and what remains unimplemented

`expectedStateSha256` fingerprints this exact array as compact UTF-8 JSON:

```js
['reconciliation-row-v1', eventId, signature, plan, completed, active, owner]
```

Values after eventId are the exact stored row values, including JSON strings and owner. The output does not automatically disclose payload/type/signature/owner; it includes the opaque hash and the operator's own supplied notes. Changing owner or other state changes the fingerprint. It is a reproducibility/stale-row detection aid for a **future** compare-and-swap executor, not a digital signature, freshness certificate, proof of external evidence or current compare-and-swap enforcement.

A `planned` result means all pending-handler decisions are explicit. It does **not** mean effects are verified, the worker is dead, a retry is safe or any change has been applied. Both planned and blocked results have `mode: 'plan_only'` and `requiresQuiescence: true`. The database's reserved flag cannot distinguish a live worker from an interrupted process; a test deliberately creates a plan while a worker is alive and confirms its reservation remains protected.

A future apply workflow must independently establish quiescence/fencing, revalidate state and decisions under an exclusive transaction, reject stale plans, and atomically audit receipt/reservation changes. That executor and its audit/migration protocol are pending. No reset SQL, takeover, automatic receipt insertion, durable scheduler, public HTTP operation or exactly-once guarantee is added here. A missing receipt still does not prove an absent effect.

## Validation and contribution boundary

Node24.22.3/Linux: strict typecheck, **76 webhook tests** and all **eight walkthroughs** passed. Eight new methods verify exact fixed-fixture fingerprint, stable/frozen/redacted output, unknown/not-completed classification and ordering, missing/duplicate/completed/foreign observations, absent/settled/version-invalid/malformed state, ownership drift, a live reserved worker with no release, missing-file/no-initialization guards, and real interrupted-process CLI portability plus a corrupted expected-evidence control with no false success output.

The original inspector now delegates its unchanged row parsing to a shared helper used by this planner. Existing writer/dispatcher/retry/schema code and previous demo snapshots remain unchanged. The planner, tests and synthetic walkthrough are original Efanntyo portfolio code under the repository MIT license; no upstream implementation or client data is included. This remains incubation for the12December candidate, not a fifth delivered repository.
