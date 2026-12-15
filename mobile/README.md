# Mobile app (Flutter)

Owner: **Almukhammed**. Android and iOS client (also builds for web, used for screenshots). UI languages: Russian, Kazakh, English.

**The app gives a preliminary assessment, not a medical diagnosis.**

## Screens (docs/07)

| Tab / screen | File | Requirements |
|--------------|------|--------------|
| Sign in / Create account with consent | `lib/screens/login_screen.dart` | FR-01, FR-08 |
| Analyze: camera / gallery, quality warning, upload | `lib/screens/capture_screen.dart` | FR-02, FR-03, FR-14 |
| Result: class, probabilities, recommendation, disclaimer | `lib/screens/result_screen.dart` | FR-04, FR-06, FR-07, FR-12 |
| History + detail + delete | `lib/screens/history_screen.dart` | FR-05, FR-11 |
| About AI: limitations, supported classes | `lib/screens/help_screen.dart` | FR-09, NFR-05 |
| Profile: language, sign out, delete account | `lib/screens/profile_screen.dart` | FR-08, FR-10, FR-11 |

Other code: `lib/api/` (REST client and models), `lib/state/app_state.dart` (session, language, secure token storage), `lib/l10n/strings.dart` (RU/KK/EN), `lib/util/photo_quality.dart` (brightness/blur check).

## Run

```bash
flutter pub get
flutter run                                                     # Android emulator -> http://10.0.2.2:8000
flutter run --dart-define=API_BASE_URL=http://<LAN-IP>:8000     # real phone
```

Start the backend first (`docs/deployment.md`).

## Test

```bash
flutter analyze
flutter test        # 16 tests: strings parity, models, photo quality, widget flows with a fake backend
```

## Known limitations

- KK/RU texts need native-speaker review (DIP-31). No usability test yet.
- Quality thresholds (brightness 50/255, Laplacian variance 40) are heuristics.
- Inference runs on the server; on-device inference is planned (DIP-34).
