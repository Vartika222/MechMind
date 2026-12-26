import { createContext, type ReactNode, useCallback, useContext, useEffect, useRef, useState } from 'react';

import { ApiClient, type User } from '../api';
import { loginError, type LoginError } from './errors';
import { firebase } from './firebase';

type State =
  | { status: 'loading' }
  | { status: 'signedOut' }
  | { status: 'signedIn'; user: User }
  | { status: 'failed'; error: LoginError }; // Firebase accepted the phone, core-api didn't

type Session = State & { retry: () => void; signOut: () => Promise<void> };

export const api = new ApiClient(firebase.idToken);

const Context = createContext<Session | null>(null);

export function SessionProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<State>({ status: 'loading' });
  const latest = useRef(0);

  const load = useCallback(async () => {
    const run = ++latest.current; // a slower, older answer must not overwrite a newer one
    setState({ status: 'loading' });
    let next: State;
    try {
      next = { status: 'signedIn', user: await api.get<User>('/v1/me') };
    } catch (error) {
      next = { status: 'failed', error: loginError(error) };
    }
    if (run === latest.current) setState(next);
  }, []);

  useEffect(
    () =>
      firebase.onChange((signedIn) => {
        api.reset();
        if (signedIn) {
          void load();
        } else {
          latest.current += 1;
          setState({ status: 'signedOut' });
        }
      }),
    [load],
  );

  return <Context.Provider value={{ ...state, retry: load, signOut: firebase.signOut }}>{children}</Context.Provider>;
}

export function useSession(): Session {
  const session = useContext(Context);
  if (!session) throw new Error('useSession needs SessionProvider');
  return session;
}
