import Constants from 'expo-constants';
import * as SecureStore from 'expo-secure-store';
import { initializeApp } from 'firebase/app';
import {
  // @ts-expect-error Only in the React Native build of firebase/auth, which its types leave out.
  getReactNativePersistence,
  initializeAuth,
  onAuthStateChanged,
  signInWithPhoneNumber,
  signOut,
} from 'firebase/auth';

import type { FirebaseLogin } from './firebase';

const config = Constants.expoConfig?.extra?.firebase;
if (!config) throw new Error('Put GoogleService-Info.plist in apps/mobile, then restart Expo.');

const storeKey = (key: string) => key.replace(/[^\w.-]/g, '_'); // all that SecureStore accepts

const auth = initializeAuth(initializeApp(config), {
  persistence: getReactNativePersistence({
    getItem: (key: string) => SecureStore.getItemAsync(storeKey(key)),
    setItem: (key: string, value: string) => SecureStore.setItemAsync(storeKey(key), value),
    removeItem: (key: string) => SecureStore.deleteItemAsync(storeKey(key)),
  }),
});

/**
 * Expo Go can't show the check that Firebase wants before it sends an SMS. Without a real answer
 * to it, Firebase accepts only the console's test numbers, so this can never send a paid SMS.
 */
const noVerifier = { type: 'recaptcha', verify: async () => 'expo-go', _reset: () => {} };

/** Used in Expo Go only. */
export const firebase: FirebaseLogin = {
  signedIn: () => auth.currentUser !== null,
  idToken: async () => {
    if (!auth.currentUser) throw new Error('signed out');
    return auth.currentUser.getIdToken();
  },
  onChange: (listener) => onAuthStateChanged(auth, (user) => listener(user !== null)),
  sendCode: (phone) => signInWithPhoneNumber(auth, phone, noVerifier),
  signOut: () => signOut(auth),
};
