import { ApiError } from '../api';

/** Keys under `error` in src/i18n. */
export type LoginError =
  | 'badPhone'
  | 'badCode'
  | 'codeExpired'
  | 'tooMany'
  | 'smsOff'
  | 'offline'
  | 'disabled'
  | 'notConfigured'
  | 'unknown';

const FIREBASE: Record<string, LoginError> = {
  'auth/invalid-phone-number': 'badPhone',
  'auth/missing-phone-number': 'badPhone',
  'auth/invalid-verification-code': 'badCode',
  'auth/missing-verification-code': 'badCode',
  'auth/code-expired': 'codeExpired',
  'auth/session-expired': 'codeExpired',
  'auth/too-many-requests': 'tooMany',
  'auth/quota-exceeded': 'tooMany',
  'auth/billing-not-enabled': 'smsOff',
  'auth/operation-not-allowed': 'smsOff', // phone login off, or region not allowed
  'auth/network-request-failed': 'offline',
  'auth/user-disabled': 'disabled',
};

const API: Record<string, LoginError> = {
  rate_limited: 'tooMany',
  account_disabled: 'disabled',
  phone_region_not_allowed: 'badPhone',
  login_not_configured: 'notConfigured',
  network: 'offline',
};

export function loginError(error: unknown): LoginError {
  if (error instanceof ApiError) return API[error.code] ?? 'unknown';
  const { code, message } = (error ?? {}) as { code?: unknown; message?: unknown };
  // On the free plan Firebase refuses real SMS with this text, not always with its own code.
  if (typeof message === 'string' && message.includes('BILLING_NOT_ENABLED')) return 'smsOff';
  return (typeof code === 'string' && FIREBASE[code]) || 'unknown';
}
