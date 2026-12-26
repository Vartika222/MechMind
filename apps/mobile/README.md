# apps/mobile: Mechanic app (Expo, iPhone first, then Android)

Phone login works today. Screens and flow: ../../docs/DESIGN.md §5. Offline sync contract: ../../docs/ARCHITECTURE.md §5.3.

```bash
pnpm i
cp .env.example .env.local      # point it at your computer's Wi-Fi address
pnpm start                      # scan the QR code with the iPhone's camera to open it in Expo Go
pnpm lint && pnpm typecheck && pnpm test    # what CI runs
```

The phone and the computer must be on the same Wi-Fi. Log in with a test number from the Firebase console.

- Do ../../docs/FIREBASE_SETUP.md first. Expo Go and the iPhone build need `GoogleService-Info.plist` in this folder, and the Android build `google-services.json` (both git-ignored).
- `src/auth/firebase.ts` picks the login library: Firebase's JavaScript one in Expo Go, which can't load native code, and the native one in our own builds. Released apps contain only the native one.
- Our own build needs Xcode or Android Studio: `pnpm ios` or `pnpm android`, then `pnpm start --dev-client`. The first time on an iPhone: open Xcode once, sign in under Settings → Accounts, connect the iPhone with a cable, and turn on Settings → Privacy & Security → Developer Mode on the phone. If signing fails, run `pnpm expo prebuild --platform ios`, open `ios/MechMind.xcworkspace` and choose your Personal Team under Signing & Capabilities. Then, on the iPhone, trust yourself under Settings → General → VPN & Device Management.
- With a free Apple Account the app expires after 7 days. Run `pnpm ios` again.
- Anything named `EXPO_PUBLIC_` ends up readable inside the app. Never put a secret there.
- Call core-api through `api` in `src/auth/session.tsx`. It adds and renews the access token.
- Strings live in `src/i18n/en.json` and `hi.json`. A test fails if one language is missing a key.
- Add native packages with `pnpm expo install <name>`, never plain `pnpm add`, so you get the version this Expo SDK builds with. Gesture handler, reanimated and worklets are listed only to pin what expo-router pulls in.
