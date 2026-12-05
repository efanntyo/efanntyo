import assert from 'node:assert/strict';
import { dispatch, DispatchFailure } from './src/dispatch.mts';

const event = { id: 'synthetic-001', type: 'work-order.closed', payload: { asset: 'SIM-01' } };
const completed = [];
const known = Object.freeze(new Error('synthetic downstream unavailable'));
let report;
try {
  await dispatch(event, [
    { id: 'audit', async run() { await Promise.resolve(); completed.push('audit'); } },
    { id: 'null-rejection', run() { throw null; } },
    { id: 'known-error', run() { throw known; } },
    { id: 'notification', async run() { await Promise.resolve(); completed.push('notification'); } }
  ]);
  assert.fail('expected mixed-outcome aggregate');
} catch (e) {
  if (!(e instanceof DispatchFailure)) throw e;
  assert.deepEqual(completed, ['audit', 'notification']);
  assert.equal(e.failures.length, 2);
  assert.equal(e.errors[0].cause, null);
  assert.equal(e.errors[1], known);
  report = { event: e.event, completed, failures: e.failures.map(f => ({ handlerId: f.handlerId, message: f.error.message })),
    nullCausePreserved: true, errorIdentityPreserved: true };
}
await dispatch(event, [{ id: 'clean-control', run() {} }]);
console.log(JSON.stringify({ status: 'PASS', ...report, successControl: true }, null, 2));
