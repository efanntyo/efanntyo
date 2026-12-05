import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
const result = spawnSync(process.execPath, [fileURLToPath(new URL('./demo.mjs', import.meta.url))], { encoding: 'utf8', timeout: 10000 });
assert.equal(result.status, 0, result.stderr);
assert.equal(result.stdout, readFileSync(new URL('./demo-output.json', import.meta.url), 'utf8'));
console.log('PASS: real demo subprocess matches the committed output');
