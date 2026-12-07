import assert from 'node:assert/strict';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
const directory = mkdtempSync(join(tmpdir(), 'webhook-sqlite-'));
const expected = [
  { phase: 'first', failed: ['notify:v1'], effects: { audit: 1, notify: 1 } },
  { phase: 'recover', executed: ['notify:v1'], skipped: ['audit:v1'], effects: { audit: 1, notify: 2 } },
  { phase: 'duplicate', executed: [], skipped: ['audit:v1', 'notify:v1'], effects: { audit: 1, notify: 2 } }
];
try {
  for (const snapshot of expected) {
    const result = spawnSync(process.execPath, [fileURLToPath(new URL('sqlite-stage.mjs', import.meta.url)),
      snapshot.phase, join(directory, 'receipts.sqlite'), join(directory, 'synthetic-effects.json')],
    { encoding: 'utf8', timeout: 10000 });
    assert.equal(result.status, 0, result.stderr);
    const actual = JSON.parse(result.stdout);
    assert.deepEqual(actual, snapshot);
    console.log(JSON.stringify(actual));
  }
} finally { rmSync(directory, { recursive: true, force: true }); }
console.log('PASS: three fresh processes preserve completed-handler receipts; temporary files removed');
