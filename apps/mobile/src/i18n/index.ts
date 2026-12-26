import { getLocales } from 'expo-localization';
import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';

import en from './en.json';
import hi from './hi.json';

// eslint-disable-next-line import/no-named-as-default-member -- `use` here is i18next's plugin hook
i18n.use(initReactI18next).init({
  resources: { en: { translation: en }, hi: { translation: hi } },
  lng: getLocales()[0]?.languageCode === 'en' ? 'en' : 'hi',
  fallbackLng: 'en',
  interpolation: { escapeValue: false },
});

export default i18n;
