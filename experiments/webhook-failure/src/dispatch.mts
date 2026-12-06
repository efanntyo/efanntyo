/** Original synthetic-event dispatcher. No network, retries or persistence. */
export interface SyntheticEvent {
  readonly id: string;
  readonly type: string;
  readonly payload: unknown;
}
export interface Handler {
  readonly id: string;
  readonly run: (event: SyntheticEvent) => unknown | PromiseLike<unknown>;
}
export interface Failure {
  readonly handlerId: string;
  readonly reason: unknown;
  readonly error: Error;
}

function identifier(value: unknown): value is string {
  return typeof value === 'string' && value.length > 0 && value === value.trim();
}

/** Do not mutate rejection values or invoke arbitrary object coercion/getters. */
function normalize(reason: unknown): Error {
  if (reason instanceof Error) return reason;
  const kind = reason === null ? 'null' : typeof reason;
  const detail = reason === null || (typeof reason !== 'object' && typeof reason !== 'function')
    ? String(reason) : `<${kind}>`;
  return new Error(`Handler rejected with ${detail}`, { cause: reason });
}

export class DispatchFailure extends AggregateError {
  readonly event: Readonly<{ id: string; type: string }>;
  readonly failures: readonly Failure[];
  constructor(event: SyntheticEvent, failures: readonly Failure[]) {
    super(failures.map(f => f.error), `${failures.length} handler(s) failed for event ${event.id}`);
    this.name = 'DispatchFailure';
    this.event = Object.freeze({ id: event.id, type: event.type });
    this.failures = Object.freeze(failures.map(f => Object.freeze({ ...f })));
  }
}

/** Shared synchronous validation and registration snapshot; invokes no callbacks. */
export function prepare(event: SyntheticEvent, handlers: readonly Handler[]): { event: SyntheticEvent; handlers: Handler[] } {
  if (!event || !identifier(event.id) || !identifier(event.type)) {
    throw new TypeError('event id/type must be nonempty strings without outer whitespace');
  }
  if (!Array.isArray(handlers)) throw new TypeError('handlers must be an array');
  const seen = new Set<string>();
  const snapshot = Array.from(handlers, handler => {
    if (!handler || !identifier(handler.id) || typeof handler.run !== 'function' || seen.has(handler.id)) {
      throw new TypeError('handlers require unique nonempty ids and callable run functions');
    }
    seen.add(handler.id);
    return { id: handler.id, run: handler.run };
  });
  // Capture context before callbacks; payload is shared and callbacks are trusted local code.
  const context = Object.freeze({ id: event.id, type: event.type });
  const delivered = Object.freeze({ ...context, payload: event.payload });
  return { event: delivered, handlers: snapshot };
}

/** Snapshot registrations, invoke every handler, settle all, then report in registration order. */
export async function dispatch(event: SyntheticEvent, handlers: readonly Handler[]): Promise<void> {
  const prepared = prepare(event, handlers);
  const delivered = prepared.event;
  const snapshot = prepared.handlers;
  const outcomes = await Promise.allSettled(snapshot.map(h => Promise.resolve().then(() => h.run(delivered))));
  const failures: Failure[] = [];
  outcomes.forEach((outcome, index) => {
    if (outcome.status === 'rejected') {
      const handler = snapshot[index]!;
      failures.push({ handlerId: handler.id, reason: outcome.reason, error: normalize(outcome.reason) });
    }
  });
  if (failures.length) throw new DispatchFailure(delivered, failures);
}
