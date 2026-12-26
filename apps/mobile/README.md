# apps/mobile: Mechanic app (Expo, iPhone first, then Android)

Phone login works today. Screens and flow: ../../docs/DESIGN.md §5. Offline sync contract: ../../docs/ARCHITECTURE.md §5.3.

```bash
pnpm i
cp .env.example .env.local      # point it at your computer's Wi-Fi address
pnpm ios                        # builds and installs a development build on your iPhone
pnpm start                      # later, when only TypeScript changed
pnpm android                    # the same as pnpm ios, for Android
pnpm lint && pnpm typecheck && pnpm test    # what CI runs
```

- Do ../../docs/FIREBASE_SETUP.md first. The iPhone build needs `GoogleService-Info.plist` in this folder and the Android one `google-services.json` (both git-ignored).
- First iPhone build: open Xcode once, sign in under Settings → Accounts, connect the iPhone with a cable, and turn on Settings → Privacy & Security → Developer Mode on the phone. If signing fails, run `pnpm expo prebuild --platform ios`, open `ios/MechMind.xcworkspace` and choose your Personal Team under Signing & Capabilities. Then, on the iPhone, trust yourself under Settings → General → VPN & Device Management.
- With a free Apple Account the app expires after 7 days. Run `pnpm ios` again.
- Expo Go can't run this app, because Firebase phone login is native code. Use the development build.
- Anything named `EXPO_PUBLIC_` ends up readable inside the app. Never put a secret there.
- Call core-api through `api` in `src/auth/session.tsx`. It adds and renews the access token.
- Strings live in `src/i18n/en.json` and `hi.json`. A test fails if one language is missing a key.
- Add native packages with `pnpm expo install <name>`, never plain `pnpm add`, so you get the version this Expo SDK builds with. Gesture handler, reanimated and worklets are listed only to pin what expo-router pulls in.
