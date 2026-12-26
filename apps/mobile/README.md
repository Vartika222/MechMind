# apps/mobile: Mechanic app (Expo, Android first)

Phone login works today. Screens and flow: ../../docs/DESIGN.md §5. Offline sync contract: ../../docs/ARCHITECTURE.md §5.3.

```bash
pnpm i
cp .env.example .env.local      # point it at your computer's Wi-Fi address
pnpm android                    # builds and installs a development build
pnpm lint && pnpm typecheck && pnpm test    # what CI runs
```

- Do ../../docs/FIREBASE_SETUP.md first. The build needs `google-services.json` in this folder (git-ignored).
- Expo Go can't run this app, because Firebase phone login is native code. Use the development build.
- Anything named `EXPO_PUBLIC_` ends up readable inside the APK. Never put a secret there.
- Call core-api through `api` in `src/auth/session.tsx`. It adds and renews the access token.
- Strings live in `src/i18n/en.json` and `hi.json`. A test fails if one language is missing a key.
- Add native packages with `pnpm expo install <name>`, never plain `pnpm add`, so you get the version this Expo SDK builds with. Gesture handler, reanimated and worklets are listed only to pin what expo-router pulls in.
