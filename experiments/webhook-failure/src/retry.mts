/** Original opt-in retries. Ledger receipts suppress settled successful handlers. */
import { setTimeout as pause } from 'node:timers/promises';
import { DispatchFailure } from './dispatch.mts';
import type { Handler, SyntheticEvent } from './dispatch.mts';
import { prepareReplay } from './replay.mts';
import type { ReplayResult } from './replay.mts';
export interface ReplayLedger { deliver(event: SyntheticEvent, handlers: readonly Handler[]): Promise<ReplayResult> }
/** Trusted handlers opt in only when replaying their work is acceptable. */
export class RetryableHandlerFailure extends Error {}
export class RetryExhausted extends Error {
  readonly attempts: number;
  constructor(attempts: number, failure: DispatchFailure) {
    super('retry attempt budget exhausted', { cause: failure });
    this.name = 'RetryExhausted'; this.attempts = attempts;
  }
}
export interface RetryOptions { readonly maxAttempts?: number; readonly delaysMs?: readonly number[]; readonly signal?: AbortSignal }
export interface RetryResult { readonly attempts: number; readonly delaysMs: readonly number[]; readonly result: ReplayResult }

/** Retry only if every failed handler opts in; never classify errors by message text. */
export async function deliverWithRetry(ledger: ReplayLedger, event: SyntheticEvent, handlers: readonly Handler[], options: RetryOptions = {}): Promise<RetryResult> {
  const maxAttempts = options.maxAttempts === undefined ? 3 : options.maxAttempts;
  if (!Number.isSafeInteger(maxAttempts) || maxAttempts < 1 || maxAttempts > 10) throw new TypeError('maxAttempts must be an integer from 1 to 10');
  const delays = options.delaysMs === undefined
    ? Array.from({ length: maxAttempts - 1 }, (_, i) => Math.min(1000, 10 * 2 ** i)) : options.delaysMs;
  if (!Array.isArray(delays) || delays.length !== maxAttempts - 1
      || Array.from(delays).some(n => !Number.isSafeInteger(n) || n < 0 || n > 60000)
      || delays.reduce((a, b) => a + b, 0) > 300000) throw new TypeError('provide one bounded integer delay per retry, total at most 300000ms');
  const planned = [...delays], signal = options.signal;
  if (signal !== undefined && !(signal instanceof AbortSignal)) throw new TypeError('signal must be an AbortSignal');
  if (!ledger || typeof ledger.deliver !== 'function') throw new TypeError('a compatible replay ledger is required');
  const input = prepareReplay(event, handlers), waited: number[] = [];
  for (let attempt = 1; attempt <= maxAttempts; attempt++) {
    signal?.throwIfAborted();
    try {
      const result = await ledger.deliver(input.event, input.handlers);
      return Object.freeze({ attempts: attempt, delaysMs: Object.freeze([...waited]), result });
    } catch (error) {
      signal?.throwIfAborted();
      if (!(error instanceof DispatchFailure) || error.failures.length === 0
          || !error.failures.every(f => f.reason instanceof RetryableHandlerFailure)) throw error;
      if (attempt === maxAttempts) throw new RetryExhausted(attempt, error);
      const delay = planned[attempt - 1]!;
      await pause(delay, undefined, { signal });
      waited.push(delay);
    }
  }
  throw new Error('unreachable retry state');
}
