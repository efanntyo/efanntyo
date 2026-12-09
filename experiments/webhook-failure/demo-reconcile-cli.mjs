import assert from 'node:assert/strict';
import { mkdtempSync, readFileSync, writeFileSync, rmSync, existsSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { planReconciliation } from './src/reconcile-plan.mts';
import { inspectReplay } from './src/inspect-replay.mts';
const directory = mkdtempSync(join(tmpdir(), 'webhook-plan-cli-'));
let report;
try {
  const database = join(directory, 'receipts.sqlite'), effectsPath = join(directory, 'effects.json');
  const child = spawnSync(process.execPath, [fileURLToPath(new URL('interruption-stage.mjs', import.meta.url)), database, effectsPath], { encoding: 'utf8', timeout: 10000 });
  assert.equal(child.status, 23, child.stderr);
  const before = readFileSync(database), effects = JSON.parse(readFileSync(effectsPath, 'utf8'));
  assert.deepEqual(effects, { audit: 1, notify: 1 });
  const request = { actor: 'synthetic-reviewer', note: 'Reviewed isolated synthetic counter after child exit23', observations: [
    { handlerId: 'notify:v1', decision: 'confirmed_completed', evidence: 'Temporary effects.json contains notify=1 after child exit23' },
  ] };
  const requestPath = join(directory, 'request.json'), output = join(directory, 'plan.json');
  writeFileSync(requestPath, JSON.stringify(request));
  const run = destination => spawnSync(process.execPath, [fileURLToPath(new URL('plan-reconciliation.mjs', import.meta.url)),
    '--database', database, '--event', 'synthetic-interruption', '--request', requestPath, '--output', destination],
    { encoding: 'utf8', cwd: tmpdir(), timeout: 10000 });
  const exported = run(output);
  assert.equal(exported.status, 0, exported.stderr);
  const artifact = readFileSync(output), plan = JSON.parse(artifact);
  assert.deepEqual(plan, planReconciliation(database, 'synthetic-interruption', request));
  assert.match(plan.expectedStateSha256, /^[a-f0-9]{64}$/);
  assert.deepEqual(plan.proposedCompleted, ['audit:v1', 'notify:v1']);
  const overwrite = run(output);
  assert.equal(overwrite.status, 1);
  assert.match(overwrite.stderr, /Output already exists/);
  assert.deepEqual(readFileSync(output), artifact);
  request.observations[0] = { handlerId: 'notify:v1', decision: 'unknown', evidence: 'No evidence reviewed yet' };
  writeFileSync(requestPath, JSON.stringify(request));
  const blockedPath = join(directory, 'blocked.json'), blocked = run(blockedPath);
  assert.equal(blocked.status, 2, blocked.stderr);
  assert.equal(JSON.parse(readFileSync(blockedPath, 'utf8')).status, 'blocked_unknown');
  const inspection = inspectReplay(database, 'synthetic-interruption');
  assert.deepEqual(inspection.completed, ['audit:v1']);
  assert.equal(inspection.state, 'reserved');
  assert.deepEqual(readFileSync(database), before);
  assert.deepEqual(JSON.parse(readFileSync(effectsPath, 'utf8')), effects);
  report = { checks_passed: true, childExitCode: child.status, exportExitCode: exported.status,
    overwriteExitCode: overwrite.status, blockedExitCode: blocked.status, mode: plan.mode,
    hasStateFingerprint: true, proposedCompleted: plan.proposedCompleted, persistedCompleted: inspection.completed,
    requiresQuiescence: plan.requiresQuiescence, databaseUnchanged: true, existingOutputUnchanged: true,
    syntheticEffects: effects, temporaryDirectoryRemoved: true };
  assert.deepEqual(report, JSON.parse(readFileSync(new URL('demo-reconcile-cli-output.json', import.meta.url), 'utf8')));
} finally { rmSync(directory, { recursive: true, force: true }); }
assert.equal(existsSync(directory), false);
console.log(JSON.stringify(report, null, 2));
