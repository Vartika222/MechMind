import { useTranslation } from 'react-i18next';
import { Text } from 'react-native';

import { useSession } from '../src/auth/session';
import { Button, Screen, styles } from '../src/ui';

/** Placeholder until the Today screen (docs/DESIGN.md §5). */
export default function Home() {
  const session = useSession();
  const { t } = useTranslation();
  if (session.status !== 'signedIn') return null;
  return (
    <Screen>
      <Text style={styles.title}>{t('home.signedInAs', { phone: session.user.phone })}</Text>
      <Button quiet label={t('home.signOut')} onPress={session.signOut} />
    </Screen>
  );
}
