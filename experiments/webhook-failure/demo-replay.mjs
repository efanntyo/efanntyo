/** Show the current manual-replay limitation with the real dispatcher. */
import assert from 'node:assert/strict';
import { dispatch, DispatchFailure } from './src/dispatch.mts';

const event = Object.freeze({ id: 'synthetic-replay-001', type: 'work-order.closed', payload: {} });
const counts = { audit: 0, notification: 0 };
const handlers = [
  { id: 'audit', run() { counts.audit++; } },
  { id: 'notification', run() {
    counts.notification++;
    if (counts.notification === 1) throw new Error('synthetic first-attempt failure');
  } }
];
let first;
try {
  await dispatch(event, handlers);
  assert.fail('the synthetic first attempt must reject');
} catch (error) {
  if (!(error instanceof DispatchFailure)) throw error;
  assert.deepEqual(error.failures.map(f => f.handlerId), ['notification']);
  assert.deepEqual(counts, { audit: 1, notification: 1 });
  first = { outcome: 'rejected', failedHandlers: ['notification'], executions: { ...counts } };
}
await dispatch(event, handlers);
assert.deepEqual(counts, { audit: 2, notification: 2 });
console.log(JSON.stringify({
  status: 'PASS', eventId: event.id, first,
  manualReplay: { outcome: 'resolved', executions: { ...counts } },
  repeatedSuccessfulHandler: true,
  limitation: 'Manual replay reruns successful handlers; no idempotency store is implemented.'
}, null, 2));
