import type { ExpoConfig } from 'expo/config';

const config: ExpoConfig = {
  name: 'MechMind',
  slug: 'mechmind',
  scheme: 'mechmind',
  version: '0.1.0',
  orientation: 'portrait',
  platforms: ['android'], // Android first (docs/DESIGN.md)
  android: {
    package: 'com.mechmind.app',
    allowBackup: false, // keeps the login session out of cloud backups
    // Git-ignored. On EAS, GOOGLE_SERVICES_JSON is a file environment variable.
    googleServicesFile: process.env.GOOGLE_SERVICES_JSON ?? './google-services.json',
  },
  plugins: [
    'expo-router',
    'expo-secure-store',
    'expo-localization',
    '@react-native-firebase/app',
    '@react-native-firebase/auth',
  ],
};

export default config;
