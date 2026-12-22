# 07 — UX prototype

**Status (December 2026):** the 5 screens are implemented in Flutter (`mobile/lib/screens/`) plus a Profile tab; screenshots of the running app (Flutter web build against the real backend and model) are in `docs/screenshots/`. A separate Figma file was not made: the working app replaced the clickable prototype. **No usability-test results exist yet; none are claimed.**

**Assessment use:** prototype of the user journey (photo → result → specialist recommendation).

## Instructions

1. Link a real Figma/Penpot file when it exists.
2. Every result screen must show the medical disclaimer and that output is not a diagnosis.
3. Record accessibility notes (contrast, tap targets) without fake audit scores.

## Prototype link

Working prototype = the Flutter app in `mobile/` (run instructions in `mobile/README.md`). Screenshots: `docs/screenshots/` (RU, KK and EN).

## Implementation map

| Screen (this doc) | Flutter file | Requirements | Implemented states |
|-------------------|--------------|--------------|--------------------|
| 1 Login / register with consent | `login_screen.dart` | FR-01, FR-08 | empty form; validation errors (e-mail, password ≥ 8); consent not given → "Create account" disabled; server errors (wrong password, e-mail taken, rate limit, no network) in the selected language; privacy notice dialog; language menu |
| 2 Camera / upload | `capture_screen.dart` | FR-02, FR-03, FR-14 | tips; camera and gallery; preview; "too dark" / "blurry" warning (does not block); > 10 MB blocked; upload in progress; server/network error with message |
| 3 Result | `result_screen.dart` | FR-04, FR-06, FR-07, FR-12 | disclaimer banner on top; photo; top class with risk chip; low-confidence chip; recommendation card; probability bars for all 7 classes (high-risk marked); "how to read probabilities"; model version |
| 4 History | `history_screen.dart` (+ result screen as detail) | FR-05, FR-11 | loading; empty; list with thumbnail, date, confidence, high-risk icon; pull to refresh; detail with delete + confirmation; error with retry |
| 5 AI limitations help | `help_screen.dart` | FR-09, NFR-05 | can / cannot; 4 known limitations (dermatoscopic training data, skin tone, 7 classes only, photo quality); when to seek care urgently; class list from `GET /classes` |
| Profile (added) | `profile_screen.dart` | FR-08, FR-10, FR-11 | profile; RU/KK/EN switch; sign out; delete account with confirmation |

## Supported languages

Russian (RU, default), Kazakh (KK) and English (EN). All strings are in `mobile/lib/l10n/strings.dart`; a test fails if a key is missing in any language. Translations were drafted by the team; **native-speaker review of KK and RU texts is still TODO(Almukhammed)**.

## Intended screens (from project description)

| Screen | Purpose | Disclaimer visible | Notes / TODO |
|--------|---------|--------------------|--------------|
| Login / register with consent | Account for history, informed consent | short | Auth details TBD; consent wording TODO, legal review TODO |
| Camera / upload | Capture or pick a photo | short reminder | Reminder that the photo is sent for processing |
| Result | Preliminary class + probabilities | **required** | "See a specialist" **required** |
| History | Past analyses | required on detail | Per-user only |
| AI limitations help | Explain what the system can and cannot do | **required** | Not treatment advice |

## User flow (text)

1. Authenticate (if required by FR); on registration, give consent to data processing.
2. Capture or select a skin photo.
3. Confirm upload and processing (wording TODO, legal review TODO).
4. View preliminary classification and probabilities.
5. Read specialist recommendation and disclaimer.
6. Optionally open history or the AI limitations help.

## Screens

### Screen 1: Login / register with consent

**Purpose:** let the user sign in or create an account and give informed consent before any photo is processed.

**Elements:** email field, password field, "Sign in" button, "Create account" link; in registration mode a consent checkbox with a short text about how photos are processed and stored, and a link to the full privacy notice; short disclaimer: "This app provides a preliminary assessment, not a medical diagnosis."

**States:** empty form; validation error (invalid email or short password); consent not given (register button disabled); network error.

**Notes:** consent wording and data handling must match the backend security notes in docs/api/. Survey findings on privacy concerns are in docs/01-evidence-of-relevance.md. Legal review of the wording: TODO.

### Screen 2: Camera and upload

**Purpose:** capture or select a photo of the skin area.

**Elements:** camera preview, shutter button, gallery picker, short capture tips (good lighting, in focus, the area fills the frame), short reminder that the photo is sent for processing with a link to the privacy notice, "Continue" button after preview.

**States:** camera permission denied; photo too dark or blurry (warning); upload in progress; network error with retry.

### Screen 3: Result

**Purpose:** show a preliminary assessment with probabilities and clear limits.

**Elements:** submitted photo, list of top predicted classes with probabilities, short plain-language explanation, recommendation to consult a specialist, always-visible disclaimer: "This is not a diagnosis."

**States:** low-confidence result (stronger recommendation to see a specialist); image not recognised as skin; server error.

### Screen 4: History

**Purpose:** let the user review and delete previous assessments.

**Elements:** list of past results (date, thumbnail, top class), detail view with the disclaimer, delete action with confirmation.

**States:** empty history; loading; deletion failed.

**Notes:** history is per-user only.

### Screen 5: AI limitations help

**Purpose:** explain what the system can and cannot do.

**Elements:** list of supported classes (must match the scope in docs/00-project-proposal.md), known limitations (dataset coverage, skin tones, photo quality), how to interpret probabilities, when to seek urgent care, link to the privacy notice, disclaimer: "Not treatment advice and not a diagnosis."

## Accessibility notes (implemented, not audited)

- Material 3 colour scheme from one seed colour; light and dark themes follow the system setting.
- Buttons have a minimum height of 48–52 dp; probability bars and the disclaimer have `Semantics` labels for screen readers.
- Risk is shown by icon + text, not colour alone.
- No contrast audit has been run: TODO.

## Prototype review log

| Date | Reviewer | Comments | Actions |
|------|----------|----------|---------|
| | | | |

## Usability evaluation

Planned method: (1) heuristic evaluation by the team with Nielsen's 10 heuristics; (2) task-based test with 5 volunteers (adults, consent): register, analyse a test image, find the result in history, delete it; record task success, time and SUS questionnaire. Status: TODO for the January stage. No results are claimed.

## PA2 update (22 December 2026)

### Coverage of the main scenarios

| Scenario | Screens | Screenshot | What prevents an error |
|---|---|---|---|
| First use | Sign-in → registration | `03_register_consent_on_ru.png` | Button stays disabled without consent |
| Analysis | Capture → preview | `04_capture_ru.png`, `05_preview_ru.png` | Dark/blur warning; > 10 MB blocked on the phone |
| Reading the result | Result | `06_result_1_ru.png`, `07_result_1_probabilities_ru.png` | Disclaimer above the result; risk shown by icon and text |
| Control of data | History, Profile | `08_history_ru.png`, `10_profile_ru.png` | Confirmation before deletion |

### New screen states (planned, PB-15, not implemented)

| State | Trigger | What the user sees | Requirement |
|---|---|---|---|
| Photo not recognised | API reports that the photo is not a skin lesion | Message, capture tips, "Retake"; no class and no probabilities | FR-16 |
| AI notice | Before the first upload after registration | Short text that an AI model makes the assessment, link to "About AI", "I understand" | NFR-09 |
| Consent withdrawn | Profile → withdraw consent | Explanation of the effect, confirmation; Analyze tab is blocked, History stays readable | FR-17 |
| Objection | Result → "I disagree with automated processing" | Short form, confirmation with the answer time (3 working days) | FR-17 |

The response format for the first state is agreed with Arman and Sultan on the first day of Sprint 4.

### Finding from the PA2 check

The privacy notice (`privacyBody`) says that photos are sent over an encrypted connection. The local demo uses plain HTTP, so this sentence is true only after TLS is set up (PB-07). Until then the app is used with test images on a local network only.

Usability test and language review: [`pa2/usability-test-plan.md`](pa2/usability-test-plan.md).
