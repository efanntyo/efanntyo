// Synthetic subprocess stage used by the restart walkthrough; no live endpoints.
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { SqliteReplay } from './src/sqlite-replay.mts';
import { DispatchFailure } from './src/dispatch.mts';
const [phase, database, effectsPath] = process.argv.slice(2);
if (!['first', 'recover', 'duplicate'].includes(phase) || !database || !effectsPath) throw new Error('phase, database and synthetic counter path required');
const effects = existsSync(effectsPath) ? JSON.parse(readFileSync(effectsPath, 'utf8')) : { audit: 0, notify: 0 };
const bump = key => { effects[key]++; writeFileSync(effectsPath, JSON.stringify(effects)); };
const ledger = new SqliteReplay(database);
try {
  const result = await ledger.deliver({ id: 'synthetic-1', type: 'work.closed', payload: { job: 'DEMO-1' } }, [
    { id: 'audit:v1', run() { bump('audit'); } },
    { id: 'notify:v1', run() { bump('notify'); if (phase === 'first') throw new Error('synthetic unavailable'); } }
  ]);
  if (phase === 'first') throw new Error('expected first-stage failure');
  console.log(JSON.stringify({ phase, ...result, effects }));
} catch (error) {
  if (phase !== 'first' || !(error instanceof DispatchFailure)
      || error.failures.length !== 1 || error.failures[0].handlerId !== 'notify:v1') throw error;
  console.log(JSON.stringify({ phase, failed: ['notify:v1'], effects }));
} finally { ledger.close(); }
