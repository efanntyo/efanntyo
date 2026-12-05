# Verify manual replay before adding idempotency

This walkthrough exposes a current limitation using the actual dispatcher. It does not implement automatic retry, a delivery queue or an idempotency store.

## Run and inspect

From `experiments/webhook-failure` on Node 24 or newer:

```sh
node demo-replay.mjs
node verify-demo.mjs
```

No install, external endpoint, credentials or real work-order data is needed. The synthetic notification handler fails exactly once. The script makes two explicit calls to `dispatch` for the same event and checks all outcomes before printing PASS. [Complete actual output](demo-replay-output.json).

| Phase | Result | Audit executions | Notification executions |
| --- | --- | ---: | ---: |
| First dispatch | Rejects; notification fails | 1 | 1 |
| Explicit second dispatch | Resolves | 2 | 2 |

The audit succeeded on the first attempt and ran again on replay. Recovery of the notification therefore does not establish exactly-once execution. These counters are deterministic fixture observations, not delivery statistics or a throughput benchmark.

```mermaid
sequenceDiagram
    participant Demo
    participant Dispatcher
    participant Audit
    participant Notification
    Demo->>Dispatcher: Dispatch synthetic event
    Dispatcher->>Audit: Invoke
    Audit-->>Dispatcher: Success, count 1
    Dispatcher->>Notification: Invoke
    Notification-->>Dispatcher: Failure, count 1
    Dispatcher-->>Demo: Aggregate failure
    Demo->>Dispatcher: Explicitly replay same event
    Dispatcher->>Audit: Invoke again
    Audit-->>Dispatcher: Success, count 2
    Dispatcher->>Notification: Invoke again
    Notification-->>Dispatcher: Success, count 2
    Dispatcher-->>Demo: Resolve
```

The diagram presents outcomes in registration order for readability; handlers are scheduled concurrently and the dispatcher waits for every settlement.

## Verify the evidence path

`verify-demo.mjs` starts both actual demo scripts with the current Node executable, bounds each child to ten seconds, requires exit status zero, and byte-compares stdout against its own module-relative JSON references. It prints success only after both children pass. It also runs from a different working directory:

```sh
node /absolute/path/to/efanntyo/experiments/webhook-failure/verify-demo.mjs
```

Three subprocess regressions copy only the walkthrough files into a temporary directory. They verify portable success, failure when the replay snapshot falsely says audit ran once, and failure when a child prints the matching snapshot but exits with status 7. A failed verifier emits no PASS output. The tests remove their temporary copies and do not edit tracked references.

With development dependencies installed, `npm run verify` includes these tests and the existing dispatcher tests. For just the three walkthrough regressions without installation:

```sh
node --test tests/walkthrough.test.mjs
```

## What the next increment must decide

Per-handler replay needs a stable event/handler key, a clear distinction between completed and failed work, conflict handling when one event ID has a different payload, and a defined response to concurrent delivery. An in-memory success ledger alone cannot atomically commit a real external side effect: a crash between the side effect and its ledger write can still cause duplicates. Keep that boundary explicit when adding recovery tests and a persistent adapter. This walkthrough deliberately retains the current duplicate behavior as a baseline.

5 December 2026: three focused subprocess tests and both real walkthroughs passed on Node 24.22.3/Linux. No dispatcher source changed for this increment. Earlier dispatcher checks were already green in CI; the configured full suite now contains 15 tests and runs on the next commit.
