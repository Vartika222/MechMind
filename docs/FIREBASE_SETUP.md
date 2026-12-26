# Phone login: setup and cost guardrails

Prices and limits checked on 2026-12-23. Recheck them before turning on billing.

## The one rule

**Keep the Firebase project on the Spark (free) plan and don't link a billing account.** With no
billing account, Firebase has nothing to charge, whatever anyone does with the app or its keys.

The catch: Firebase [only sends real SMS](https://firebase.google.com/pricing) on the paid Blaze
plan. On Spark you log in with **test numbers**: up to 10 numbers with fixed codes, and no SMS.
That covers building and demos. Real mechanics logging in needs [billing](#before-turning-on-real-sms).

The Firebase console also shows "sent SMS daily quota of 10/day" for a project without billing, which
contradicts the pricing page. Nobody has tested whether those 10 arrive. Either way they are free.

## Setup (about 15 minutes)

1. Create a project at [console.firebase.google.com](https://console.firebase.google.com). Google
   Analytics isn't needed. Check that the plan at the bottom left says **Spark**.
2. **Authentication → Sign-in method → Phone**: enable it. Under *Phone numbers for testing* add a
   few made-up +91 numbers starting with 6 to 9, with codes that are hard to guess (not `123456`).
   Turn the provider on and save before adding numbers. Share them inside the team only: a test number and its code are a working login.
3. **Authentication → Settings → SMS region policy**: allow **India only**.
4. **Project settings → Your apps → iOS**: add an app with bundle ID `com.mechmind.app`. Download
   `GoogleService-Info.plist` into `apps/mobile/`. Git ignores it. Skip the console's other steps,
   the build does them.
5. In `infra/.env`, set `FIREBASE_PROJECT_ID` to the project ID and `JWT_SIGNING_KEY` to the output
   of `openssl rand -hex 32`.

For Android as well:

1. **Project settings → Your apps → Android**: add an app with package name `com.mechmind.app`.
   Download `google-services.json` into `apps/mobile/`. Git ignores it.
2. In `apps/mobile`, run `pnpm i && pnpm expo prebuild --platform android`, then
   `keytool -list -v -keystore android/app/debug.keystore -alias androiddebugkey -storepass android`.
   Add the SHA-1 and SHA-256 it prints to the Android app in the console, and download
   `google-services.json` again.

## iPhone without Xcode

Use [Expo Go](https://expo.dev/go) from the App Store, as described in `apps/mobile/README.md`. Login
there works with the test numbers only: Firebase refuses to send an SMS to any other number, because
Expo Go can't show its check for bots. Checked on 2026-12-26: a real number gets
`billing-not-enabled` on Spark, test number codes work.

Expo Go is for building and demos. The Bluetooth scanner and real SMS need our own build.

## Our own iPhone build, without the paid Apple membership

You need a Mac with [Xcode](https://developer.apple.com/xcode/system-requirements) and any Apple
Account. The paid Apple Developer Program isn't needed yet. What
[a free account](https://developer.apple.com/support/compare-memberships) changes:

- The app stops opening 7 days after it was installed. Run `pnpm ios` again to renew it.
- It works on your own devices only, up to 3 of them. Sending it to a garage through TestFlight or
  the App Store needs the paid membership.
- Firebase normally checks that a login comes from our app with a silent push, which needs a key
  from the paid membership. Without it, Firebase opens a short reCAPTCHA page before the code is sent.

## What is secret and what isn't

| Thing | Secret? | Where it lives |
|---|---|---|
| `JWT_SIGNING_KEY` | **Yes.** Anyone with it can log in as anyone | `infra/.env`, or the host's secret store |
| Test numbers and codes | **Yes**, within the team | Firebase console |
| Firebase service account key | We don't use one. **Never create one** | Nowhere |
| `GoogleService-Info.plist`, `google-services.json` and the API keys in them | [No](https://firebase.google.com/docs/projects/api-keys). Every installed app contains them, so they can't be hidden. Kept out of git anyway | `apps/mobile/`, EAS file variables |
| Firebase project ID | No | `infra/.env` |

In Google Cloud, leave the Firebase key's *API restrictions* as Firebase set them, and never add
other APIs (Gemini, Maps) to that key. Use a separate key for those, on the server only.

## Guardrails in the code

| Guardrail | Stops |
|---|---|
| App: 1 SMS a minute and 3 an hour per device, Indian mobiles only | Impatient tapping. **Not** an attacker, who would skip our app |
| Server: 30 logins per 10 minutes per IP, 20 an hour per phone, 120 requests a minute per user | Guessing and flooding |
| Server: +91 only, 30-minute access tokens, instant lock-out with `disabled_at`, 1 MB bodies | Abuse of accounts and memory |
| Server won't start with a short signing key, and login is off until it's configured | Forgetting to configure it |
| CI secret scan, plus GitHub push protection | Committing a key to this public repo |

## Before turning on real SMS

Firebase sends SMS directly from the app, so our server can't cap it. Once billing is on:

- India costs [about $0.07 per SMS](https://cloud.google.com/identity-platform/pricing), charged when
  sent, whether or not the person logs in. The first 10 a day are free.
- Firebase's published ceiling is [3,000 SMS a day](https://firebase.google.com/docs/auth/limits), so
  the worst day is roughly **$210**. Upgrading to Identity Platform removes that ceiling. Don't.
- Budget alerts only send an email. They don't stop spending.

Do all of these first:

- [ ] SMS region policy still allows India only
- [ ] Turn on [App Check](https://firebase.google.com/docs/app-check) with App Attest on iPhone and
      Play Integrity on Android, and enforce it for Authentication, so that only our real app can ask for an SMS
- [ ] Delete the test numbers
- [ ] Remove the debug SHA fingerprints and add the release ones. Every Expo project shares the same
      debug key, so anyone can sign an app with it
- [ ] Budget alerts at ₹100, ₹500 and ₹1,000, to more than one person
- [ ] Two-step verification on every Google account with access to the project
- [ ] Decide who watches the *Usage* tab. Many SMS sent but few logins means abuse: unlink billing
