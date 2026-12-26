import * as SecureStore from 'expo-secure-store';

/**
 * Limits how often this phone asks for an SMS code. It stops impatient tapping from costing
 * money. It does not stop an attacker, who would skip our app: that is what the Firebase
 * console settings in docs/FIREBASE_SETUP.md are for.
 */
export const MIN_GAP_MS = 60_000;
export const MAX_PER_HOUR = 3;
const HOUR_MS = 3_600_000;
const KEY = 'sms-sends';

function recent(sends: number[], now: number): number[] {
  return sends.filter((at) => at <= now && now - at < HOUR_MS).sort((a, b) => a - b);
}

/** Milliseconds until another SMS may be requested. 0 means now. */
export function waitMs(sends: number[], now: number): number {
  const window = recent(sends, now);
  const last = window.at(-1);
  if (last === undefined) return 0;
  const gap = last + MIN_GAP_MS - now;
  const oldestCounted = window.at(-MAX_PER_HOUR);
  const hourly = oldestCounted === undefined ? 0 : oldestCounted + HOUR_MS - now;
  return Math.max(0, gap, hourly);
}

async function load(): Promise<number[]> {
  try {
    const stored: unknown = JSON.parse((await SecureStore.getItemAsync(KEY)) ?? '[]');
    return Array.isArray(stored) ? stored.filter((at) => typeof at === 'number') : [];
  } catch {
    return [];
  }
}

export async function currentWaitMs(): Promise<number> {
  return waitMs(await load(), Date.now());
}

/** Call before asking Firebase to send, so that a crash or an error still counts. */
export async function recordSend(): Promise<void> {
  const now = Date.now();
  await SecureStore.setItemAsync(KEY, JSON.stringify([...recent(await load(), now), now]));
}
