// Intentional exit: run through demo-interruption.mjs so only temporary data is used.
import { writeFileSync } from 'node:fs';
import { SqliteReplay } from './src/sqlite-replay.mts';
const [database, effectsPath] = process.argv.slice(2);
if (!database || !effectsPath) throw new Error('temporary database and counter paths required');
const ledger = new SqliteReplay(database);
const effects = { audit: 0, notify: 0 };
await ledger.deliver({ id: 'synthetic-interruption', type: 'work.closed', payload: { label: 'SYNTHETIC-PRIVATE' } }, [
  { id: 'audit:v1', run() { effects.audit++; writeFileSync(effectsPath, JSON.stringify(effects)); } },
  { id: 'notify:v1', async run() {
    // Audit fulfillment and its receipt commit run before this next event-loop turn.
    await new Promise(resolve => setImmediate(resolve));
    effects.notify++; writeFileSync(effectsPath, JSON.stringify(effects));
    process.exit(23); // effect exists, but this handler never fulfills or stores success
  } }
]);
throw new Error('expected intentional interruption');
