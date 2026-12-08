import test from 'node:test';
import assert from 'node:assert/strict';
import { startReceiver } from '../src/http-receiver.mts';
import { MemoryReplay } from '../src/replay.mts';
const event = { id: 'synthetic-1', type: 'inventory.updated', payload: { count: 2 } };
async function fixture(t, handlers, ledger, maxBytes) {
  const receiver = await startReceiver(handlers, ledger, maxBytes);
  t.after(() => new Promise((resolve, reject) => receiver.server.close(e => e ? reject(e) : resolve())));
  assert.equal(receiver.server.address().address, '127.0.0.1');
  return async (body = event, options = {}) => {
    const result = await fetch(receiver.url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body), ...options });
    return { status: result.status, body: await result.json() };
  };
}
test('HTTP retries failed work, suppresses completed duplicates and rejects conflicts', async t => {
  let audit = 0, notify = 0;
  const post = await fixture(t, [{ id: 'audit', run() { audit++; } }, { id: 'notify', run() { if (++notify === 1) throw new Error('private'); } }]);
  assert.deepEqual(await post(), { status: 503, body: { error: 'handlers_failed', failed: ['notify'] } });
  assert.deepEqual(await post(), { status: 200, body: { executed: ['notify'], skipped: ['audit'] } });
  assert.deepEqual(await post(), { status: 200, body: { executed: [], skipped: ['audit', 'notify'] } });
  assert.equal((await post({ ...event, payload: 3 })).status, 409);
  assert.deepEqual([audit, notify], [1, 2]);
});
test('invalid HTTP inputs invoke no callbacks and consume no capacity', async t => {
  let calls = 0;
  const post = await fixture(t, [{ id: 'audit', run() { calls++; } }], new MemoryReplay(1), 120);
  for (const input of [null, [], {}, { ...event, id: '' }, { ...event, extra: true }, { id: 'x', type: 'x' }]) assert.equal((await post(input)).status, 400);
  assert.equal((await post(event, { body: '{' })).status, 400);
  assert.equal((await post(event, { body: Buffer.from([0xff]) })).status, 400);
  assert.equal((await post({ ...event, payload: 'é'.repeat(70) })).status, 413);
  assert.equal((await post(event, { headers: { 'Content-Type': 'text/plain' } })).status, 415);
  assert.equal((await post(event, { headers: { 'Content-Type': 'application/json', 'Content-Encoding': 'gzip' } })).status, 415);
  assert.equal((await post(event, { method: 'GET', body: undefined })).status, 405);
  assert.equal(calls, 0);
  assert.equal((await post()).status, 200);
  assert.equal((await post({ ...event, id: 'second' })).status, 503);
  assert.equal(calls, 1);
});
test('concurrent HTTP same-event attempt stays busy until settlement', async t => {
  let enter, release;
  const entered = new Promise(r => enter = r), pending = new Promise(r => release = r);
  const post = await fixture(t, [{ id: 'wait', async run() { enter(); await pending; } }]);
  const first = post();
  await entered;
  try { assert.deepEqual(await post(), { status: 409, body: { error: 'event_busy' } }); }
  finally { release(); }
  assert.equal((await first).status, 200);
});
test('unexpected ledger errors are redacted and unknown routes do not deliver', async t => {
  let calls = 0;
  const receiver = await startReceiver([], { async deliver() { calls++; throw new Error('secret'); } });
  t.after(() => new Promise(resolve => receiver.server.close(resolve)));
  let result = await fetch(receiver.url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(event) });
  assert.equal(result.status, 500);
  assert.deepEqual(await result.json(), { error: 'internal_error' });
  result = await fetch(receiver.url + '?wrong=1');
  assert.equal(result.status, 404);
  assert.equal(calls, 1);
});
test('invalid startup configuration fails before listening', async () => {
  await assert.rejects(startReceiver([], undefined, 0), TypeError);
  await assert.rejects(startReceiver([{ id: '', run() {} }]), TypeError);
});
test('SQLite-backed HTTP receipts survive a new receiver and ledger instance', async t => {
  const { mkdtempSync, rmSync } = await import('node:fs');
  const { tmpdir } = await import('node:os');
  const { join } = await import('node:path');
  const { SqliteReplay } = await import('../src/sqlite-replay.mts');
  const directory = mkdtempSync(join(tmpdir(), 'http-receipts-'));
  t.after(() => rmSync(directory, { recursive: true, force: true }));
  let calls = 0;
  for (const expected of [{ executed: ['audit'], skipped: [] }, { executed: [], skipped: ['audit'] }]) {
    const ledger = new SqliteReplay(join(directory, 'receipts.db'));
    const receiver = await startReceiver([{ id: 'audit', run() { calls++; } }], ledger);
    try {
      const result = await fetch(receiver.url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(event) });
      assert.equal(result.status, 200);
      assert.deepEqual(await result.json(), expected);
    } finally { await new Promise(resolve => receiver.server.close(resolve)); ledger.close(); }
  }
  assert.equal(calls, 1);
});
test('HTTP walkthrough runs from another working directory', async () => {
  const { spawnSync } = await import('node:child_process');
  const { fileURLToPath } = await import('node:url');
  const { tmpdir } = await import('node:os');
  const result = spawnSync(process.execPath, [fileURLToPath(new URL('../demo-http.mjs', import.meta.url))], { cwd: tmpdir(), encoding: 'utf8', timeout: 15000 });
  assert.equal(result.status, 0, result.stderr);
  assert.match(result.stdout, /PASS: real loopback requests/);
});
test('oversized unfinished chunked upload receives 413 without invoking handlers', async t => {
  const { request } = await import('node:http');
  let calls = 0;
  const receiver = await startReceiver([{ id: 'audit', run() { calls++; } }], undefined, 32);
  t.after(() => new Promise(resolve => receiver.server.close(resolve)));
  const result = await new Promise((resolve, reject) => {
    const upload = request(receiver.url, { method: 'POST', headers: { 'Content-Type': 'application/json', 'Transfer-Encoding': 'chunked' } }, response => {
      let text = '';
      response.setEncoding('utf8');
      response.on('data', chunk => text += chunk);
      response.on('end', () => { upload.destroy(); resolve({ status: response.statusCode, body: JSON.parse(text) }); });
    });
    upload.on('error', reject);
    upload.setTimeout(5000, () => upload.destroy(new Error('no bounded-body response')));
    upload.write('x'.repeat(33)); // Deliberately never end the upload.
  });
  assert.deepEqual(result, { status: 413, body: { error: 'body_too_large' } });
  assert.equal(calls, 0);
});
