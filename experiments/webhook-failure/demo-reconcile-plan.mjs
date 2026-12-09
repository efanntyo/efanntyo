import assert from 'node:assert/strict';
import { mkdtempSync, readFileSync, rmSync, existsSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { planReconciliation } from './src/reconcile-plan.mts';
import { inspectReplay } from './src/inspect-replay.mts';
import { SqliteReplay } from './src/sqlite-replay.mts';
import { ReplayBusy } from './src/replay.mts';
const directory = mkdtempSync(join(tmpdir(), 'webhook-plan-'));
let report;
try {
  const database = join(directory, 'receipts.sqlite'), effectsPath = join(directory, 'effects.json');
  const child = spawnSync(process.execPath, [fileURLToPath(new URL('interruption-stage.mjs', import.meta.url)), database, effectsPath], { encoding: 'utf8', timeout: 10000 });
  assert.equal(child.status, 23, child.stderr);
  const before = readFileSync(database), effects = JSON.parse(readFileSync(effectsPath, 'utf8'));
  assert.deepEqual(effects, { audit: 1, notify: 1 });
  const request = { actor: 'synthetic-reviewer', note: 'Read isolated synthetic counter after child exit23', observations: [
    { handlerId: 'notify:v1', decision: 'unknown', evidence: 'No evidence reviewed yet' },
  ] };
  const blocked = planReconciliation(database, 'synthetic-interruption', request);
  assert.equal(blocked.status, 'blocked_unknown');
  request.observations[0] = { handlerId: 'notify:v1', decision: 'confirmed_completed', evidence: 'Temporary effects.json shows notify=1 after child exit23' };
  const planned = planReconciliation(database, 'synthetic-interruption', request);
  assert.equal(planned.status, 'planned');
  assert.deepEqual(planned.proposedCompleted, ['audit:v1', 'notify:v1']);
  assert.deepEqual(planned.replayable, []);
  assert.match(planned.expectedStateSha256, /^[a-f0-9]{64}$/);
  assert.equal(blocked.expectedStateSha256, planned.expectedStateSha256);
  let callbacks = 0;
  const ledger = new SqliteReplay(database);
  try {
    await assert.rejects(ledger.deliver({ id: 'synthetic-interruption', type: 'work.closed', payload: { label: 'SYNTHETIC-PRIVATE' } },
      ['audit:v1', 'notify:v1'].map(id => ({ id, run() { callbacks++; } }))), ReplayBusy);
  } finally { ledger.close(); }
  assert.deepEqual(inspectReplay(database, 'synthetic-interruption').completed, ['audit:v1']);
  assert.deepEqual(readFileSync(database), before);
  assert.deepEqual(JSON.parse(readFileSync(effectsPath, 'utf8')), effects);
  report = { checks_passed: true, childExitCode: child.status, mode: planned.mode,
    beforeEvidence: blocked.status, afterEvidence: planned.status, proposedCompleted: planned.proposedCompleted,
    replayable: planned.replayable, sameStateFingerprint: true, requiresQuiescence: planned.requiresQuiescence,
    persistedCompleted: ['audit:v1'], reservationRetained: true, replay: 'ReplayBusy', replayCallbacks: callbacks,
    syntheticEffects: effects, databaseUnchanged: true };
  assert.deepEqual(report, JSON.parse(readFileSync(new URL('demo-reconcile-plan-output.json', import.meta.url), 'utf8')));
} finally { rmSync(directory, { recursive: true, force: true }); }
assert.equal(existsSync(directory), false);
console.log(JSON.stringify(report, null, 2));
