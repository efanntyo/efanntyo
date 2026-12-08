import assert from 'node:assert/strict';
import { startReceiver } from './src/http-receiver.mts';
const effects = { audit: 0, notify: 0 };
const { server, url } = await startReceiver([
  { id: 'audit', run() { effects.audit++; } },
  { id: 'notify', run() { if (++effects.notify === 1) throw new Error('synthetic transient failure'); } },
]);
try {
  const event = { id: 'http-demo-1', type: 'inventory.updated', payload: { quantity: 2 } };
  const statuses = [], replies = [];
  for (const value of [event, event, event, { ...event, payload: { quantity: 3 } }]) {
    const result = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(value) });
    statuses.push(result.status);
    replies.push(await result.json());
  }
  assert.deepEqual(statuses, [503, 200, 200, 409]);
  assert.deepEqual(replies, [
    { error: 'handlers_failed', failed: ['notify'] },
    { executed: ['notify'], skipped: ['audit'] },
    { executed: [], skipped: ['audit', 'notify'] },
    { error: 'event_conflict' },
  ]);
  assert.deepEqual(effects, { audit: 1, notify: 2 });
  console.log(JSON.stringify({ statuses, effects, successfulReplay: replies[1], duplicate: replies[2] }, null, 2));
} finally {
  await new Promise((resolve, reject) => server.close(error => error ? reject(error) : resolve()));
}
console.log('PASS: real loopback requests preserve successful receipts and close the listener');
