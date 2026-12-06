/** Compare process-local completion receipts with the raw manual-replay baseline. */
import assert from 'node:assert/strict';
import { MemoryReplay, ReplayConflict } from './src/replay.mts';
import { DispatchFailure } from './src/dispatch.mts';

const event = { id: 'synthetic-ledger-001', type: 'work-order.closed', payload: { asset: 'SIM-01' } };
const ledger = new MemoryReplay(10);
const executions = { audit: 0, notification: 0 };
const handlers = [
  { id: 'audit:v1', run() { executions.audit++; } },
  { id: 'notification:v1', run() {
    if (++executions.notification === 1) throw new Error('synthetic transient failure');
  } }
];
try {
  await ledger.deliver(event, handlers);
  assert.fail('expected first-attempt notification failure');
} catch (error) {
  if (!(error instanceof DispatchFailure)) throw error;
  assert.deepEqual(error.failures.map(f => f.handlerId), ['notification:v1']);
}
const recovered = await ledger.deliver(event, handlers);
assert.deepEqual(recovered, { executed: ['notification:v1'], skipped: ['audit:v1'] });
const duplicate = await ledger.deliver(event, handlers);
assert.deepEqual(duplicate, { executed: [], skipped: ['audit:v1', 'notification:v1'] });
await assert.rejects(ledger.deliver({ ...event, payload: { asset: 'SIM-02' } }, handlers), ReplayConflict);
assert.deepEqual(executions, { audit: 1, notification: 2 });
console.log(JSON.stringify({ status: 'PASS', eventId: event.id, recovered, duplicate, executions,
  changedPayloadRejected: true, scope: 'One in-memory ledger; restart loses receipts.' }, null, 2));
