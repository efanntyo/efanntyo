/** Original local SQLite completion receipts; external effects are not transactional. */
import { DatabaseSync } from 'node:sqlite';
import { randomUUID } from 'node:crypto';
import { dispatch } from './dispatch.mts';
import type { Handler, SyntheticEvent } from './dispatch.mts';
import { prepareReplay, ReplayBusy, ReplayCapacity, ReplayConflict } from './replay.mts';
import type { ReplayResult } from './replay.mts';
import { REPLAY_APPLICATION, REPLAY_SCHEMA_VERSION } from './replay-schema.mts';

export class SqliteReplay {
  #db: DatabaseSync;
  #maxEvents: number;
  #active = 0;
  constructor(path: string, maxEvents = 1000) {
    if (typeof path !== 'string' || !path.trim() || path === ':memory:') throw new TypeError('a local database file path is required');
    if (!Number.isSafeInteger(maxEvents) || maxEvents < 1) throw new TypeError('maxEvents must be a positive safe integer');
    this.#maxEvents = maxEvents;
    this.#db = new DatabaseSync(path);
    try {
      this.#db.exec('PRAGMA busy_timeout = 1000; PRAGMA synchronous = FULL;');
      this.#transaction(() => {
        const app = this.#db.prepare('PRAGMA application_id').get()?.application_id;
        const version = this.#db.prepare('PRAGMA user_version').get()?.user_version;
        const count = this.#db.prepare("SELECT count(*) AS n FROM sqlite_master WHERE type = 'table'").get()?.n;
        if (app === 0 && version === 0 && count === 0) {
          this.#db.exec(`CREATE TABLE replay_events (
            id TEXT PRIMARY KEY, signature TEXT NOT NULL, plan TEXT NOT NULL,
            completed TEXT NOT NULL, owner TEXT,
            active INTEGER NOT NULL CHECK(active IN (0,1)),
            CHECK ((active = 0 AND owner IS NULL) OR (active = 1 AND owner IS NOT NULL))
          ) STRICT; PRAGMA application_id = ${REPLAY_APPLICATION}; PRAGMA user_version = ${REPLAY_SCHEMA_VERSION};`);
        } else if (app !== REPLAY_APPLICATION || version !== REPLAY_SCHEMA_VERSION) {
          throw new Error('unrecognized replay database or schema version; database preserved');
        }
      });
    } catch (error) { this.#db.close(); throw error; }
  }

  #transaction<T>(action: () => T): T {
    this.#db.exec('BEGIN IMMEDIATE');
    try { const result = action(); this.#db.exec('COMMIT'); return result; }
    catch (error) { this.#db.exec('ROLLBACK'); throw error; }
  }

  #completed(value: unknown, ids: readonly string[]): string[] {
    if (typeof value !== 'string') throw new Error('invalid stored receipts');
    const parsed: unknown = JSON.parse(value);
    if (!Array.isArray(parsed) || parsed.some(id => typeof id !== 'string' || !ids.includes(id))
        || new Set(parsed).size !== parsed.length) throw new Error('invalid stored receipts');
    return parsed as string[];
  }

  async deliver(event: SyntheticEvent, handlers: readonly Handler[]): Promise<ReplayResult> {
    const input = prepareReplay(event, handlers);
    const id = input.event.id, owner = randomUUID(), ids = input.handlers.map(h => h.id);
    const completed = this.#transaction(() => {
      const row = this.#db.prepare('SELECT * FROM replay_events WHERE id = ?').get(id);
      let done: string[] = [];
      if (row) {
        if (row.signature !== input.signature || row.plan !== input.plan) throw new ReplayConflict('event conflicts with recorded type, payload or ordered handler IDs');
        if (row.active !== 0) throw new ReplayBusy('event active or interrupted; reconciliation required before replay');
        done = this.#completed(row.completed, ids);
        this.#db.prepare('UPDATE replay_events SET active = 1, owner = ? WHERE id = ?').run(owner, id);
      } else {
        const count = Number(this.#db.prepare('SELECT count(*) AS n FROM replay_events').get()?.n);
        if (count >= this.#maxEvents) throw new ReplayCapacity('ledger full; existing receipts retained');
        this.#db.prepare('INSERT INTO replay_events VALUES (?, ?, ?, ?, ?, 1)')
          .run(id, input.signature, input.plan, '[]', owner);
      }
      return new Set(done);
    });
    const pending = input.handlers.filter(h => !completed.has(h.id));
    const skipped = ids.filter(id => completed.has(id));
    this.#active++;
    try {
      await dispatch(input.event, pending.map(handler => ({ id: handler.id, run: async e => {
        await handler.run(e);
        this.#transaction(() => {
          const row = this.#db.prepare('SELECT completed FROM replay_events WHERE id = ? AND owner = ? AND active = 1').get(id, owner);
          if (!row) throw new Error('lost event ownership while recording completion');
          const done = this.#completed(row.completed, ids);
          if (!done.includes(handler.id)) done.push(handler.id);
          this.#db.prepare('UPDATE replay_events SET completed = ? WHERE id = ? AND owner = ?')
            .run(JSON.stringify(done), id, owner);
        });
      } })));
      return Object.freeze({ executed: Object.freeze(pending.map(h => h.id)), skipped: Object.freeze(skipped) });
    } finally {
      try {
        const result = this.#db.prepare('UPDATE replay_events SET active = 0, owner = NULL WHERE id = ? AND owner = ? AND active = 1').run(id, owner);
        if (Number(result.changes) !== 1) throw new Error('lost event ownership while releasing reservation');
      } finally { this.#active--; }
    }
  }

  close(): void {
    if (this.#active) throw new ReplayBusy('cannot close while local deliveries are active');
    this.#db.close();
  }
}
