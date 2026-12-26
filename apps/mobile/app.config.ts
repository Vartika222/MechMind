import type { ExpoConfig } from 'expo/config';
import { withProjectBuildGradle } from 'expo/config-plugins';

/**
 * Firebase Android 35 is compiled with Kotlin 2.4, which Expo 58's Kotlin 2.2 can't read. Stay on
 * the last 34.x until Expo moves on: https://github.com/invertase/react-native-firebase/issues/9418
 */
function withOlderAndroidFirebase(config: ExpoConfig): ExpoConfig {
  return withProjectBuildGradle(config, (gradle) => {
    gradle.modResults.contents += `
ext {
  set('react-native', [versions: [firebase: [bom: '34.18.0']]])
}
`;
    return gradle;
  });
}

const config: ExpoConfig = {
  name: 'MechMind',
  slug: 'mechmind',
  scheme: 'mechmind',
  version: '0.1.0',
  orientation: 'portrait',
  platforms: ['ios', 'android'], // iPhone first (docs/DESIGN.md)
  // Both Firebase files are git-ignored. On EAS, the variables are file environment variables.
  ios: {
    bundleIdentifier: 'com.mechmind.app',
    googleServicesFile: process.env.GOOGLE_SERVICE_INFO_PLIST ?? './GoogleService-Info.plist',
  },
  android: {
    package: 'com.mechmind.app',
    allowBackup: false, // keeps the login session out of cloud backups
    googleServicesFile: process.env.GOOGLE_SERVICES_JSON ?? './google-services.json',
  },
  plugins: [
    'expo-router',
    'expo-secure-store',
    'expo-localization',
    ['expo-build-properties', { ios: { useFrameworks: 'dynamic' } }], // Firebase's iOS SDK needs it
    '@react-native-firebase/app',
    '@react-native-firebase/auth',
  ],
};

export default withOlderAndroidFirebase(config);
