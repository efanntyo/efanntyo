# Export a reconciliation plan for review

Node 24+, no runtime dependency. This CLI exports the existing [read-only planner](RECONCILIATION_PLAN.md) result, including every observation and its state fingerprint. It never applies the proposal, writes receipts, executes handlers or releases a reservation.

## Self-contained quickstart

From `experiments/webhook-failure`:

```sh
node demo-reconcile-cli.mjs
# Or: npm run demo:reconcile-cli
```

The walkthrough creates only temporary synthetic files. A real child exits 23 after notification produces an effect without a success receipt. The CLI exports a full plan from another working directory; a second export to the same path fails without changing it. An unknown-evidence request produces a separate blocked artifact. Stored receipts stay audit-only, the event stays reserved, database/counter bytes stay unchanged, and temporary files are removed. Assertions precede the final report; [exact stdout](demo-reconcile-cli-output.json) is regression-checked.

## CLI and request

For your own isolated synthetic database, created by this lab and containing a reserved event:

```sh
node plan-reconciliation.mjs --database /path/to/receipts.sqlite \
  --event synthetic-interruption --request /path/to/evidence.json \
  --output /path/to/new-plan.json
```

All paths are relative to the caller's working directory unless absolute. The output parent must exist. Flags take separate values, appear at most once and accept no unknown flags. `--help` prints usage. Omit `--output` to print the complete plan to stdout; with `--output`, stdout is only a compact written/status summary. A successful summary is:

```json
{"written":true,"mode":"plan_only","status":"planned","requiresQuiescence":true}
```

A matching request for the interruption fixture has exactly these keys:

```json
{
  "actor": "synthetic-reviewer",
  "note": "Reviewed isolated synthetic counter after child exit 23",
  "observations": [
    {
      "handlerId": "notify:v1",
      "decision": "confirmed_completed",
      "evidence": "Temporary effects.json contains notify=1 after child exit 23"
    }
  ]
}
```

This JSON alone does not prove any effect. The walkthrough generates/checks its matching temporary counter and database; do not reuse the assertion for a different event. Exactly one observation is required per pending handler. Use `confirmed_not_completed` only with appropriate evidence for another execution; use `unknown` when evidence is insufficient. Actor/note/evidence are operator assertions, not authenticated identity or independently attested evidence. Extra top-level/observation keys are rejected, including an invented quiescence override. The planner's existing ID/text/state validation remains authoritative.

The request must be a regular, valid UTF-8 JSON file of at most 1 MiB; the CLI bounds bytes actually read, including a file growing after it was opened. Keep inputs/output parents on a trusted local filesystem. JSON is parsed with Node's standard JSON parser; duplicate JSON member names are not separately detected. No stdin, network fetch, public endpoint or hostile-filesystem guarantee is provided.

| Exit code | Result |
| --- | --- |
| 0 | `planned` review artifact exported, or `--help` shown; no recovery applied |
| 2 | Valid `blocked_unknown` artifact exported; unresolved evidence remains |
| 1 | Arguments, request, database/evidence validation or publication failed; diagnostics go to stderr |

Exit2 intentionally still emits/saves a blocked artifact. Scripts must distinguish this from completed planning. File-mode stdout omits the full plan; inspect the new JSON file for `observations`, `expectedStateSha256`, `originalCompleted`, `proposedCompleted`, `replayable` and `unresolved`.

## Publication and boundaries

`--output` always requires a **new** path. A complete JSON file is staged in a private temporary sibling directory and published with a same-filesystem hard link that refuses an existing destination. Existing files, database/evidence aliases and symlinks are not overwritten. Two exporters racing for one path produce one complete winner and one exit 1. There is no clobber/rename fallback; filesystems without hard-link support fail. Normal completion/failure removes this process's staging directory; a process kill can leave it behind. Output mode is0600 on POSIX (subject to the process umask); Windows permissions/ACLs depend on the platform. No fsync/power-loss durability guarantee is claimed. Stdout redirection is controlled by the caller and does not have this no-overwrite protection.

The artifact includes your supplied notes, so keep them synthetic and nonconfidential. It does not automatically include raw payload, signature or reservation-owner data. Generic validation errors do not echo those fields. `requiresQuiescence: true` is a requirement, not proof the worker has stopped. The fingerprint binds the observed row but neither authenticates the artifact nor enforces freshness/CAS. Transactional application, independent quiescence/fencing, stale-state rejection and atomic database audit remain unimplemented. Missing receipts still do not prove missing effects.

## Reproducibility and contribution

```sh
npm ci --ignore-scripts
npm run verify
```

Node 24.22.3/Linux: strict TypeScript check, 85 webhook tests and nine walkthroughs pass. Eight added test methods exercise file/stdout export from another working directory, complete API-equivalent artifacts, blocked exit 2, existing-file/database/evidence/dangling-symlink preservation, malformed/oversized/invalid-UTF8/extra-key/argument rejection, payload-redacted storage errors, two competing real exporters and exact walkthrough stdout. Source database bytes are checked independently. This is correctness evidence on small fixtures, not scaling or production-readiness evidence.

Original Efanntyo code under the repository MIT license; only Node built-ins are used at runtime. No upstream implementation, private business data or historical client project is bundled. The original planner, inspector, dispatcher, retry logic, SQLite writer/schema and earlier walkthrough outputs are unchanged in this increment. Four delivered showcases remain; this is still the 12 December candidate's incubator.

## 10 December correction: FIFO requests fail promptly on POSIX

The original CLI opened requests with blocking read-only flags before checking the file type. A named pipe with no writer therefore waited indefinitely, even though the documented contract accepts only regular files. On Node 24.22.3/Linux, the regression test timed out after two seconds before this fix. Opening with `O_RDONLY | O_NONBLOCK` now lets the existing descriptor-based regular-file check reject the FIFO with exit1 and the generic evidence-request error. No database, receipt, output or FIFO is changed; no staging directory is created. Descriptor validation still follows open, avoiding a separate path-stat/open race. Regular file/stdout exports and all nine walkthroughs retain their previous results.

The new regression creates an actual FIFO with the POSIX `mkfifo` utility and invokes the real CLI with a valid reserved database; it requires exit1 rather than a timeout/signal and checks artifact preservation. It is skipped on Windows. This is a verified POSIX FIFO correction, not a general cancellation/deadline guarantee for network filesystems, devices, arbitrary opens or SQLite. Windows named pipes and ACLs were not tested. Filesystem trust boundaries above still apply.
