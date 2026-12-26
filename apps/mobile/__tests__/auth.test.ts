import { ApiClient, ApiError } from '../src/api';
import { loginError } from '../src/auth/errors';
import { toIndianMobile } from '../src/auth/phone';
import { waitMs } from '../src/auth/smsGuard';
import en from '../src/i18n/en.json';
import hi from '../src/i18n/hi.json';

jest.mock('expo-secure-store', () => ({}));

describe('toIndianMobile', () => {
  it.each(['9876543210', '98765 43210', '+91 98765-43210', '09876543210', '919876543210'])(
    'accepts %s',
    (input) => expect(toIndianMobile(input)).toBe('+919876543210'),
  );
  it('keeps a number that itself starts with 91', () =>
    expect(toIndianMobile('9198765432')).toBe('+919198765432'));
  it.each(['', '12345', '1876543210', '+12025550123', '98765432101', 'abcdefghij'])(
    'rejects "%s"',
    (input) => expect(toIndianMobile(input)).toBeNull(),
  );
});

describe('waitMs', () => {
  const now = 10_000_000;
  const minutesAgo = (...m: number[]) => m.map((x) => now - x * 60_000);

  it('allows the first SMS', () => expect(waitMs([], now)).toBe(0));
  it('makes a resend wait a minute', () =>
    expect(waitMs([now - 10_000], now)).toBe(50_000));
  it('allows the third SMS in an hour', () => expect(waitMs(minutesAgo(30, 20), now)).toBe(0));
  it('blocks the fourth until the first is an hour old', () =>
    expect(waitMs(minutesAgo(50, 30, 20), now)).toBe(10 * 60_000));
  it('forgets old sends', () => expect(waitMs(minutesAgo(90, 80, 70), now)).toBe(0));
  it('does not lock the phone out if its clock was wrong', () =>
    expect(waitMs([now + 86_400_000], now)).toBe(0));
});

describe('loginError', () => {
  it('explains the free plan refusing real SMS', () =>
    expect(loginError({ code: 'auth/unknown', message: 'x BILLING_NOT_ENABLED x' })).toBe('smsOff'));
  it('maps server codes', () =>
    expect(loginError(new ApiError('rate_limited', 429))).toBe('tooMany'));
  it('survives anything', () => expect(loginError(undefined)).toBe('unknown'));
});

it('has every string in both languages', () => {
  const keys = (o: object, prefix = ''): string[] =>
    Object.entries(o).flatMap(([k, v]) =>
      typeof v === 'object' ? keys(v, `${prefix}${k}.`) : [prefix + k],
    );
  expect(keys(hi)).toEqual(keys(en));
});

describe('ApiClient', () => {
  const calls: string[] = [];
  let meStatuses: number[] = [];
  let issued = 0;

  beforeEach(() => {
    calls.length = 0;
    meStatuses = [];
    issued = 0;
    process.env.EXPO_PUBLIC_API_URL = 'http://localhost:8080/';
    globalThis.fetch = jest.fn(async (url: string) => {
      const path = url.replace('http://localhost:8080', '');
      calls.push(path);
      if (path === '/v1/auth/session') {
        issued += 1;
        const body = { access_token: `t${issued}`, expires_in: 1800 };
        return { ok: true, status: 200, json: async () => body };
      }
      const status = meStatuses.shift() ?? 200;
      return { ok: status === 200, status, json: async () => ({ code: 'c', id: 'u' }) };
    }) as unknown as typeof fetch;
  });

  it('exchanges once for parallel calls', async () => {
    const client = new ApiClient(async () => 'firebase');
    await Promise.all([client.get('/v1/me'), client.get('/v1/me')]);
    expect(calls.filter((c) => c === '/v1/auth/session')).toHaveLength(1);
  });

  it('renews once after a 401, then gives up', async () => {
    const client = new ApiClient(async () => 'firebase');
    meStatuses = [401, 200];
    await expect(client.get('/v1/me')).resolves.toEqual({ code: 'c', id: 'u' });
    meStatuses = [401, 401];
    await expect(client.get('/v1/me')).rejects.toMatchObject({ status: 401 });
    expect(issued).toBe(3);
  });

  it('drops a token that arrives after sign-out', async () => {
    const client = new ApiClient(async () => 'firebase');
    const inFlight = client.get('/v1/me');
    client.reset();
    await expect(inFlight).rejects.toMatchObject({ code: 'signed_out' });
  });
});
