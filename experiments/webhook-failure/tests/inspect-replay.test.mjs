import assert from 'node:assert/strict';
import { test } from 'node:test';
import { DatabaseSync } from 'node:sqlite';
import { mkdtempSync, readFileSync, rmSync, existsSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { SqliteReplay } from '../src/sqlite-replay.mts';
import { inspectReplay } from '../src/inspect-replay.mts';
const event = { id: 'one', type: 'synthetic', payload: { secret: 'not-for-export' } };
function workspace(t) {
  const directory = mkdtempSync(join(tmpdir(), 'inspect-replay-'));
  t.after(() => rmSync(directory, { recursive: true, force: true }));
  return join(directory, 'receipts.sqlite');
}
test('settled receipt inspection is immutable, ordered, redacted and byte-preserving', async t => {
  const path = workspace(t), ledger = new SqliteReplay(path);
  await ledger.deliver(event, [{ id: 'a', run() {} }, { id: 'b', run() {} }]); ledger.close();
  const db = new DatabaseSync(path); db.exec(`UPDATE replay_events SET completed = '["b","a"]'`); db.close();
  const before = readFileSync(path), report = inspectReplay(path, 'one');
  assert.deepEqual(report, { eventId: 'one', state: 'settled', completed: ['a', 'b'], pending: [] });
  assert.equal(JSON.stringify(report).includes('secret'), false);
  assert.deepEqual(Object.keys(report), ['eventId', 'state', 'completed', 'pending']);
  assert.throws(() => report.completed.push('tamper'), TypeError);
  assert.throws(() => { report.state = 'reserved'; }, TypeError);
  assert.equal(inspectReplay(path, 'unknown'), null);
  assert.deepEqual(readFileSync(path), before);
});
test('reserved means active-or-interrupted and inspection does not release live work', async t => {
  const path = workspace(t), ledger = new SqliteReplay(path);
  let release, entered; const gate = new Promise(r => { release = r; }); const started = new Promise(r => { entered = r; });
  const running = ledger.deliver(event, [{ id: 'h', async run() { entered(); await gate; } }]); await started;
  const before = readFileSync(path);
  assert.deepEqual(inspectReplay(path, 'one'), { eventId: 'one', state: 'reserved', completed: [], pending: ['h'] });
  assert.deepEqual(readFileSync(path), before);
  release(); await running; ledger.close();
  assert.deepEqual(inspectReplay(path, 'one'), { eventId: 'one', state: 'settled', completed: ['h'], pending: [] });
});
test('unsupported versions and inconsistent stored plans/receipts are refused without writes', async t => {
  const path = workspace(t), ledger = new SqliteReplay(path);
  await ledger.deliver(event, [{ id: 'h', run() {} }]); ledger.close();
  const db = new DatabaseSync(path);
  db.exec('PRAGMA user_version = 2');
  let before = readFileSync(path); assert.throws(() => inspectReplay(path, 'one'), /schema version/);
  assert.deepEqual(readFileSync(path), before); db.exec('PRAGMA user_version = 1');
  for (const [plan, completed] of [['["h","h"]', '[]'], ['["h"]', '["unknown"]'],
    ['["h"]', '["h","h"]'], ['{}', '[]'], ['["h"]', 'not JSON']]) {
    db.prepare('UPDATE replay_events SET plan = ?, completed = ?').run(plan, completed);
    before = readFileSync(path); assert.throws(() => inspectReplay(path, 'one'));
    assert.deepEqual(readFileSync(path), before);
  }
  db.exec(`PRAGMA ignore_check_constraints=ON; UPDATE replay_events SET plan='["h"]', completed='[]', active=1, owner=NULL`);
  before = readFileSync(path); assert.throws(() => inspectReplay(path, 'one'), /inconsistent/);
  assert.deepEqual(readFileSync(path), before); db.close();
});
test('missing database and invalid IDs cannot create or initialize a file', t => {
  const path = workspace(t);
  for (const id of ['', ' padded ', null]) assert.throws(() => inspectReplay(path, id), TypeError);
  assert.throws(() => inspectReplay(path, 'one')); assert.equal(existsSync(path), false);
  for (const path of ['', ':memory:']) assert.throws(() => inspectReplay(path, 'one'), TypeError);
  const db = new DatabaseSync(path); db.exec('CREATE TABLE unrelated(x)'); db.close();
  const before = readFileSync(path); assert.throws(() => inspectReplay(path, 'one'), /unrecognized/);
  assert.deepEqual(readFileSync(path), before);
});
