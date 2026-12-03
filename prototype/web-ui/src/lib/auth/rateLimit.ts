/*
 * In-memory sliding-window limiter for failed logins. State lives on `globalThis` of the server process, so it resets on
 * a restart and is per instance (serverless: per warm instance): a speed bump against guessing, not a guarantee.
 */
export class FailureLimiter {
  private hits = new Map<string, number[]>();

  private readonly max: number;
  private readonly windowMs: number;
  private readonly maxKeys: number;

  constructor(max: number, windowMs: number, maxKeys = 5000) {
    this.max = max;
    this.windowMs = windowMs;
    this.maxKeys = maxKeys;
  }

  private recent(key: string, now: number): number[] {
    const list = (this.hits.get(key) ?? []).filter((t) => now - t < this.windowMs);
    if (list.length) this.hits.set(key, list);
    else this.hits.delete(key);
    return list;
  }

  /** May this key try again? When not, how many seconds until it may. */
  check(key: string, now = Date.now()): { allowed: boolean; retryAfterS: number } {
    const list = this.recent(key, now);
    if (list.length < this.max) return { allowed: true, retryAfterS: 0 };
    return { allowed: false, retryAfterS: Math.max(1, Math.ceil((list[0] + this.windowMs - now) / 1000)) };
  }

  fail(key: string, now = Date.now()): void {
    const list = this.recent(key, now);
    list.push(now);
    this.hits.set(key, list);
    if (this.hits.size > this.maxKeys) {
      // drop the oldest keys (insertion order) so an attacker cannot grow the map without bound
      for (const k of this.hits.keys()) {
        this.hits.delete(k);
        if (this.hits.size <= this.maxKeys * 0.9) break;
      }
    }
  }

  reset(key: string): void {
    this.hits.delete(key);
  }
}
