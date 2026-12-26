import { isRunningInExpoGo } from 'expo';

/** The part of Firebase phone login that the app uses. Errors carry Firebase's `auth/...` codes. */
export type FirebaseLogin = {
  signedIn: () => boolean;
  idToken: () => Promise<string>;
  onChange: (listener: (signedIn: boolean) => void) => () => void;
  sendCode: (phone: string) => Promise<{ confirm: (code: string) => Promise<unknown> }>;
  signOut: () => Promise<void>;
};

// Loaded on demand: the native library stops Expo Go at import. `__DEV__` keeps the Expo Go
// version out of the released app.
/* eslint-disable @typescript-eslint/no-require-imports */
export const firebase: FirebaseLogin =
  __DEV__ && isRunningInExpoGo()
    ? require('./firebaseExpoGo').firebase
    : require('./firebaseNative').firebase;
