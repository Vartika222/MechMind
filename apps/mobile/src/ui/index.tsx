import type { ReactNode } from 'react';
import {
  ActivityIndicator,
  KeyboardAvoidingView,
  Platform,
  Pressable,
  StyleSheet,
  Text,
  View,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';

const INK = '#14213D';

export function Screen({ children }: { children: ReactNode }) {
  // Android makes room for the keyboard by itself. iOS draws it over the buttons.
  return (
    <SafeAreaView style={styles.page}>
      <KeyboardAvoidingView
        behavior={Platform.OS === 'ios' ? 'padding' : undefined}
        style={styles.screen}
      >
        {children}
      </KeyboardAvoidingView>
    </SafeAreaView>
  );
}

type ButtonProps = { label: string; onPress: () => void; disabled?: boolean; quiet?: boolean };

export function Button({ label, onPress, disabled = false, quiet = false }: ButtonProps) {
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityState={{ disabled }}
      disabled={disabled}
      onPress={onPress}
      style={[styles.button, quiet ? styles.quiet : styles.solid, disabled && styles.disabled]}
    >
      <Text style={[styles.buttonText, quiet && styles.quietText]}>{label}</Text>
    </Pressable>
  );
}

export function ErrorText({ children }: { children: string }) {
  return (
    <View accessibilityLiveRegion="polite">
      <Text style={styles.error}>⚠ {children}</Text>
    </View>
  );
}

export function Loading() {
  return (
    <Screen>
      <ActivityIndicator size="large" color={INK} />
    </Screen>
  );
}

export const styles = StyleSheet.create({
  page: { flex: 1, backgroundColor: '#FFFFFF' },
  screen: { flex: 1, padding: 24, gap: 16, justifyContent: 'center' },
  title: { fontSize: 24, fontWeight: '700', color: INK },
  note: { fontSize: 14, lineHeight: 20, color: '#3D4A66' },
  input: {
    minHeight: 60,
    borderWidth: 2,
    borderColor: INK,
    borderRadius: 12,
    paddingHorizontal: 16,
    fontSize: 24,
    color: INK,
  },
  button: {
    minHeight: 56, // docs/DESIGN.md §7
    borderRadius: 12,
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: 16,
  },
  solid: { backgroundColor: INK },
  quiet: { backgroundColor: '#FFFFFF' },
  disabled: { opacity: 0.5 },
  buttonText: { fontSize: 18, fontWeight: '600', color: '#FFFFFF' },
  quietText: { color: INK },
  error: { fontSize: 16, fontWeight: '600', color: '#B00020' },
});
