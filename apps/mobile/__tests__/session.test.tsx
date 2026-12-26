import { act, render, screen } from '@testing-library/react-native';
import { Text } from 'react-native';

import { SessionProvider, useSession } from '../src/auth/session';

let mockNotify: (signedIn: boolean) => void = () => {};
jest.mock('../src/auth/firebase', () => ({
  firebase: {
    idToken: async () => 'firebase-token',
    onChange: (listener: typeof mockNotify) => {
      mockNotify = listener;
      return () => {};
    },
  },
}));

function Probe() {
  const session = useSession();
  const detail = session.status === 'signedIn' ? session.user.phone : '';
  return <Text>{`${session.status} ${detail}`.trim()}</Text>;
}

const auth = (signedIn: boolean) => act(async () => mockNotify(signedIn));

beforeEach(() => {
  process.env.EXPO_PUBLIC_API_URL = 'http://localhost:8080';
});

function serve(status: number, body: object) {
  globalThis.fetch = jest.fn(async (url: string) => ({
    ok: status === 200,
    status,
    json: async () =>
      status === 200 && url.endsWith('/session') ? { access_token: 't', expires_in: 1800 } : body,
  })) as unknown as typeof fetch;
}

it('follows Firebase in and out', async () => {
  serve(200, { phone: '+919876543210' });
  await render(
    <SessionProvider>
      <Probe />
    </SessionProvider>,
  );
  expect(screen.getByText('loading')).toBeTruthy();
  await auth(true);
  expect(await screen.findByText('signedIn +919876543210')).toBeTruthy();
  await auth(false);
  expect(screen.getByText('signedOut')).toBeTruthy();
});

it('is not signed in when core-api refuses the user', async () => {
  serve(403, { code: 'account_disabled' });
  await render(
    <SessionProvider>
      <Probe />
    </SessionProvider>,
  );
  await auth(true);
  expect(await screen.findByText('failed')).toBeTruthy();
});
