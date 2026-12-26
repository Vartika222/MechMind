import { getAuth, getIdToken, onAuthStateChanged, signOut } from '@react-native-firebase/auth';
import { createContext, type ReactNode, useCallback, useContext, useEffect, useRef, useState } from 'react';

import { ApiClient, type User } from '../api';
import { loginError, type LoginError } from './errors';

type State =
  | { status: 'loading' }
  | { status: 'signedOut' }
  | { status: 'signedIn'; user: User }
  | { status: 'failed'; error: LoginError }; // Firebase accepted the phone, core-api didn't

type Session = State & { retry: () => void; signOut: () => Promise<void> };

export const api = new ApiClient(async () => {
  const user = getAuth().currentUser;
  if (!user) throw new Error('signed out');
  return getIdToken(user);
});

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
      onAuthStateChanged(getAuth(), (user) => {
        api.reset();
        if (user) {
          void load();
        } else {
          latest.current += 1;
          setState({ status: 'signedOut' });
        }
      }),
    [load],
  );

  const leave = useCallback(() => signOut(getAuth()), []);

  return <Context.Provider value={{ ...state, retry: load, signOut: leave }}>{children}</Context.Provider>;
}

export function useSession(): Session {
  const session = useContext(Context);
  if (!session) throw new Error('useSession needs SessionProvider');
  return session;
}
