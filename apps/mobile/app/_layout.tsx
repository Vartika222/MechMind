import '../src/i18n';

import { Stack } from 'expo-router';
import { StatusBar } from 'expo-status-bar';
import { useTranslation } from 'react-i18next';
import { SafeAreaProvider } from 'react-native-safe-area-context';

import { SessionProvider, useSession } from '../src/auth/session';
import { Button, ErrorText, Loading, Screen } from '../src/ui';

function Routes() {
  const session = useSession();
  const { t } = useTranslation();
  if (session.status === 'loading') return <Loading />;
  if (session.status === 'failed') {
    return (
      <Screen>
        <ErrorText>{t(`error.${session.error}`)}</ErrorText>
        <Button label={t('retry')} onPress={session.retry} />
        <Button quiet label={t('home.signOut')} onPress={session.signOut} />
      </Screen>
    );
  }
  return (
    <Stack screenOptions={{ headerShown: false }}>
      <Stack.Protected guard={session.status === 'signedIn'}>
        <Stack.Screen name="index" />
      </Stack.Protected>
      <Stack.Protected guard={session.status === 'signedOut'}>
        <Stack.Screen name="login" />
      </Stack.Protected>
    </Stack>
  );
}

export default function RootLayout() {
  return (
    <SafeAreaProvider>
      <StatusBar style="dark" />
      <SessionProvider>
        <Routes />
      </SessionProvider>
    </SafeAreaProvider>
  );
}
