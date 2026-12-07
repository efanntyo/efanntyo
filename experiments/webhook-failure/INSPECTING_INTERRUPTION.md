# Inspect an interrupted delivery without changing it

The [SQLite adapter](SQLITE_REPLAY.md) deliberately leaves an active reservation blocked after a process interruption. This walkthrough makes the receipt/side-effect gap visible before designing a reconciliation operation. It does not clear a reservation, replay pending work automatically or establish exactly-once effects.

## Run the checked interruption

Requires Node 24+ with built-in SQLite. From the repository root, without installing packages or running an external service:

```sh
node experiments/webhook-failure/demo-interruption.mjs
```

An absolute script path also works from another directory. The wrapper creates a temporary database and synthetic counter file, then launches a child that intentionally exits with code **23** after notification's effect but before its fulfillment/receipt. This is an injected process exit, not a power-loss or SIGKILL durability test. Run the wrapper, rather than pointing the internal `interruption-stage.mjs` helper at existing data.

The wrapper expects that exact exit code, opens the receipt for read-only inspection, confirms the same delivery raises `ReplayBusy`, and verifies zero replay callbacks. It compares database bytes before and after inspection/refused replay. Temporary files are removed before any success output. The wrapper itself exits 0 only after every check succeeds.

Expected evidence ([complete committed object](demo-interruption-output.json)):

| Evidence | Audit | Notification |
| --- | --- | --- |
| Synthetic side-effect counter after child exit | 1 | 1 |
| Committed success receipt | present | absent |
| Inspection list | `completed` | `pending` |
| Additional callbacks on refused replay | 0 | 0 |

The receipt state is `reserved`, replay is `ReplayBusy`, and `databaseUnchanged` is true. Final output line:

```text
PASS: interrupted receipt inspected without writes; replay blocked; temporary files removed
```

The notification example is the key limitation: **pending means no committed success receipt, not that the effect did not happen**. A failed receipt write or interruption can leave this gap. The synthetic counter is independent demonstration evidence; a production reconciliation process would need authoritative downstream evidence.

## Read-only API

```typescript
import { inspectReplay } from './src/inspect-replay.mts';
const evidence = inspectReplay('/existing/local/directory/receipts.sqlite', 'synthetic-interruption');
// null for an unknown event in a recognized database; otherwise:
// { eventId, state: 'reserved' | 'settled', completed: [...], pending: [...] }
```

The function opens an **existing** database with `readOnly: true`; it never initializes a missing file or calls the writer's reservation path. It checks the application's schema identity and reads the event in one SELECT. The returned object and both arrays are frozen; handler IDs are presented in recorded plan order, rather than callback completion order. Unknown schema versions, duplicate/invalid stored IDs, receipts outside the plan and inconsistent active/owner state throw. Invalid input and missing files also throw; they are not represented as an empty successful receipt.

| Field | Interpretation |
| --- | --- |
| `state: reserved` | A reservation exists. Inspection cannot distinguish a live worker from an interrupted one |
| `state: settled` | No active reservation. This does not imply every handler succeeded; inspect both lists |
| `completed` | Handler IDs with recorded success receipts; not an independent audit of external effects |
| `pending` | Plan IDs without success receipts; external effects may already exist |
| `null` | Event ID absent in this recognized database at the time of the SELECT |

Payload, canonical signature and owner token are omitted from the result. Event/handler IDs remain visible; the output is not a general anonymization mechanism. Database contents and callers are trusted local input. There is no reservation release, lease expiry, takeover, callback invocation, repair or reconciliation method in this API. A concurrent worker may progress immediately after the read; this evidence is a snapshot, not authorization to replay.

Before a future reconciliation action, determine whether the original worker can still act and inspect actual downstream outcomes for every handler without a receipt. Preserve evidence and account for the effect/receipt gap. This increment intentionally provides no SQL UPDATE recipe that could overlap a live worker or silently re-enable an external effect.

## Validation and contribution

7 December 2026 evening, Node 24.22.3/Linux: strict TypeScript checking, all **46 tests** and five real walkthroughs passed locally. Eight new tests cover immutable/redacted/order-stable inspection, live reservations, unsupported schemas, malformed stored state, missing files, an actual interrupted child from another working directory, swapped receipt identities despite equal counts, wrong child exit and expected exit without database artifacts. Negative walkthrough checks must fail without printing success. The three original demo snapshots and settled-restart workflow remain unchanged.

Run `npm ci --ignore-scripts` then `npm run verify` inside `experiments/webhook-failure` to reproduce the configured checks. Dependency lock and license boundary are unchanged. Efanntyo implemented the inspector, original synthetic interruption scenario and verification controls; no upstream engine or operational data is bundled. The writer's reservation semantics/schema are unchanged; schema identity constants are now shared with inspection.

This remains candidate incubation inside the profile repository, not a fifth delivered showcase. Next: define auditable reconciliation decisions, then the loopback receiver. No production recovery, arbitrary database audit, distributed safety, load capacity or power-loss guarantee is claimed.
