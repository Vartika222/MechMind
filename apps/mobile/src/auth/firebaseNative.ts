import {
  getAuth,
  getIdToken,
  onAuthStateChanged,
  signInWithPhoneNumber,
  signOut,
} from '@react-native-firebase/auth';

import type { FirebaseLogin } from './firebase';

/** Used by every real build. */
export const firebase: FirebaseLogin = {
  signedIn: () => getAuth().currentUser !== null,
  idToken: async () => {
    const user = getAuth().currentUser;
    if (!user) throw new Error('signed out');
    return getIdToken(user);
  },
  onChange: (listener) => onAuthStateChanged(getAuth(), (user) => listener(user !== null)),
  sendCode: async (phone) => {
    const confirmation = await signInWithPhoneNumber(getAuth(), phone);
    return { confirm: (code) => confirmation.confirm(code) };
  },
  signOut: () => signOut(getAuth()),
};
