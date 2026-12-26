import {
  type ConfirmationResult,
  getAuth,
  signInWithPhoneNumber,
} from '@react-native-firebase/auth';
import { useEffect, useRef, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Text, TextInput } from 'react-native';

import { loginError, type LoginError } from '../src/auth/errors';
import { toIndianMobile } from '../src/auth/phone';
import { currentWaitMs, recordSend } from '../src/auth/smsGuard';
import { Button, ErrorText, Screen, styles } from '../src/ui';

function clock(ms: number): string {
  const seconds = Math.ceil(ms / 1000);
  return `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}`;
}

/** Milliseconds left until `until`, ticking once a second while there are any. */
function useCountdown(until: number): number {
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const tick = () => {
      setNow(Date.now());
      if (Date.now() >= until) clearInterval(timer);
    };
    const timer = setInterval(tick, 1000);
    tick();
    return () => clearInterval(timer);
  }, [until]);
  return Math.max(0, until - now);
}

export default function Login() {
  const { t } = useTranslation();
  const [phone, setPhone] = useState('');
  const [code, setCode] = useState('');
  const [sent, setSent] = useState<{ to: string; confirmation: ConfirmationResult } | null>(null);
  const [error, setError] = useState<LoginError | null>(null);
  const [nextSendAt, setNextSendAt] = useState(0);
  const [busy, setBusy] = useState(false);
  const running = useRef(false); // state updates too late to stop a double tap
  const wait = useCountdown(nextSendAt);

  const refreshWait = async () => setNextSendAt(Date.now() + (await currentWaitMs()));

  useEffect(() => {
    // The limit outlives a restart of the app.
    currentWaitMs().then((ms) => setNextSendAt(Date.now() + ms));
  }, []);

  const run = async (work: () => Promise<void>) => {
    if (running.current) return;
    running.current = true;
    setBusy(true);
    setError(null);
    try {
      await work();
    } catch (e) {
      // Android can read the SMS and sign in by itself, which makes a typed code fail.
      if (!getAuth().currentUser) setError(loginError(e));
    } finally {
      running.current = false;
      setBusy(false);
    }
  };

  const send = (to: string | null) =>
    run(async () => {
      if (!to) return setError('badPhone');
      if ((await currentWaitMs()) > 0) return refreshWait();
      await recordSend();
      await refreshWait();
      const confirmation = await signInWithPhoneNumber(getAuth(), to);
      setCode('');
      setSent({ to, confirmation });
    });

  // On success SessionProvider sees the new user and leaves this screen.
  const verify = () => run(async () => void (await sent?.confirmation.confirm(code)));

  const sendLabel = (label: string) =>
    wait > 0 ? t('login.resendIn', { time: clock(wait) }) : label;

  if (!sent) {
    return (
      <Screen>
        <Text style={styles.title}>{t('login.phoneTitle')}</Text>
        <TextInput
          accessibilityLabel={t('login.phoneLabel')}
          autoComplete="tel"
          autoFocus
          keyboardType="phone-pad"
          maxLength={16}
          onChangeText={setPhone}
          placeholder="98765 43210"
          style={styles.input}
          value={phone}
        />
        {error && <ErrorText>{t(`error.${error}`)}</ErrorText>}
        <Text style={styles.note}>{t('login.consent')}</Text>
        <Button
          disabled={busy || wait > 0}
          label={sendLabel(t('login.send'))}
          onPress={() => send(toIndianMobile(phone))}
        />
      </Screen>
    );
  }

  return (
    <Screen>
      <Text style={styles.title}>{t('login.codeTitle', { phone: sent.to })}</Text>
      <TextInput
        accessibilityLabel={t('login.codeLabel')}
        autoComplete="sms-otp"
        autoFocus
        keyboardType="number-pad"
        maxLength={6}
        onChangeText={(text) => setCode(text.replace(/\D/g, ''))}
        style={styles.input}
        value={code}
      />
      {error && <ErrorText>{t(`error.${error}`)}</ErrorText>}
      <Button disabled={busy || code.length !== 6} label={t('login.verify')} onPress={verify} />
      <Button
        quiet
        disabled={busy || wait > 0}
        label={sendLabel(t('login.resend'))}
        onPress={() => send(sent.to)}
      />
      <Button
        quiet
        disabled={busy}
        label={t('login.changeNumber')}
        onPress={() => {
          setSent(null);
          setError(null);
        }}
      />
    </Screen>
  );
}
