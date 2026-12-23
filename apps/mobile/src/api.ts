export class ApiError extends Error {
  constructor(
    readonly code: string,
    readonly status = 0,
  ) {
    super(code);
  }
}

export type User = { id: string; phone: string; name: string | null; lang: 'en' | 'hi' };
type SessionResponse = { access_token: string; expires_in: number; user: User };

const TIMEOUT_MS = 15_000;
const RENEW_EARLY_MS = 60_000;

function baseUrl(): string {
  const url = process.env.EXPO_PUBLIC_API_URL ?? '';
  // Login tokens must not travel in the clear outside a developer's own Wi-Fi.
  if (!url || (!__DEV__ && !url.startsWith('https://'))) throw new ApiError('login_not_configured');
  return url.replace(/\/+$/, '');
}

async function request<T>(path: string, init: RequestInit): Promise<T> {
  const url = baseUrl() + path;
  const abort = new AbortController();
  const timer = setTimeout(() => abort.abort(), TIMEOUT_MS);
  try {
    const response = await fetch(url, { ...init, signal: abort.signal });
    const body = await response.json().catch(() => null);
    if (!response.ok) throw new ApiError(body?.code ?? 'http_error', response.status);
    return body as T;
  } catch (error) {
    throw error instanceof ApiError ? error : new ApiError('network');
  } finally {
    clearTimeout(timer);
  }
}

/**
 * Calls core-api as the signed-in user. Our access token lives in memory only and is renewed
 * from Firebase's own session, which costs no SMS.
 */
export class ApiClient {
  private token: { value: string; renewAt: number } | null = null;
  private pending: Promise<string> | null = null;
  private generation = 0;

  constructor(private readonly firebaseIdToken: () => Promise<string>) {}

  /** Forget the token, so that the next user can never act as the last one. */
  reset(): void {
    this.token = null;
    this.pending = null;
    this.generation += 1;
  }

  async get<T>(path: string): Promise<T> {
    const token = await this.accessToken();
    try {
      return await this.authorized<T>(path, token);
    } catch (error) {
      if (!(error instanceof ApiError) || error.status !== 401) throw error;
      if (this.token?.value === token) this.token = null;
      return this.authorized<T>(path, await this.accessToken());
    }
  }

  private authorized<T>(path: string, token: string): Promise<T> {
    return request<T>(path, { headers: { Authorization: `Bearer ${token}` } });
  }

  private accessToken(): Promise<string> {
    if (this.token && Date.now() < this.token.renewAt) return Promise.resolve(this.token.value);
    if (!this.pending) {
      const pending = this.exchange().finally(() => {
        if (this.pending === pending) this.pending = null;
      });
      this.pending = pending;
    }
    return this.pending;
  }

  private async exchange(): Promise<string> {
    const generation = this.generation;
    const session = await request<SessionResponse>('/v1/auth/session', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ firebase_id_token: await this.firebaseIdToken() }),
    });
    if (generation !== this.generation) throw new ApiError('signed_out');
    this.token = {
      value: session.access_token,
      renewAt: Date.now() + session.expires_in * 1000 - RENEW_EARLY_MS,
    };
    return session.access_token;
  }
}
