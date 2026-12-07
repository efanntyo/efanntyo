import assert from 'node:assert/strict';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { inspectReplay } from './src/inspect-replay.mts';
import { SqliteReplay } from './src/sqlite-replay.mts';
import { ReplayBusy } from './src/replay.mts';
const directory = mkdtempSync(join(tmpdir(), 'webhook-interruption-'));
let report;
try {
  const database = join(directory, 'receipts.sqlite'), effectsPath = join(directory, 'effects.json');
  const child = spawnSync(process.execPath, [fileURLToPath(new URL('interruption-stage.mjs', import.meta.url)), database, effectsPath],
    { encoding: 'utf8', timeout: 10000 });
  assert.equal(child.status, 23, `intentional exit missing: ${child.stderr}`);
  const before = readFileSync(database);
  const receipt = inspectReplay(database, 'synthetic-interruption');
  let callbacks = 0;
  const ledger = new SqliteReplay(database);
  try {
    await assert.rejects(ledger.deliver({ id: 'synthetic-interruption', type: 'work.closed', payload: { label: 'SYNTHETIC-PRIVATE' } },
      ['audit:v1', 'notify:v1'].map(id => ({ id, run() { callbacks++; } }))), ReplayBusy);
  } finally { ledger.close(); }
  assert.deepEqual(readFileSync(database), before, 'inspection/refused replay changed database');
  report = { exitCode: child.status, receipt, syntheticEffects: JSON.parse(readFileSync(effectsPath, 'utf8')),
    replay: 'ReplayBusy', replayCallbacks: callbacks, databaseUnchanged: true };
  assert.deepEqual(report, JSON.parse(readFileSync(new URL('demo-interruption-output.json', import.meta.url), 'utf8')),
    'interruption evidence mismatch');
} finally { rmSync(directory, { recursive: true, force: true }); }
console.log(JSON.stringify(report, null, 2));
console.log('PASS: interrupted receipt inspected without writes; replay blocked; temporary files removed');
