# PA2 — Usability test and language review plan

**Owner:** Almukhammed. **Backlog:** PB-05 and PB-08 (Git ID DIP-31, YouTrack DIP-36). **Due:** 15 January 2027. **Test case:** TC-36.
**Status:** plan only. No session has been held and no result is claimed.

## 1. Questions

1. Can a first-time user get from registration to a result without help?
2. Does the user understand that the result is not a diagnosis and know what to do next?
3. Can the user find and delete own data?

## 2. Participants and ethics

- Five adults (18+) who have not seen the app. At least two use the Kazakh interface and two the Russian one.
- Consent before the session: purpose, what is recorded, right to stop at any time.
- Participants use a prepared test image and a throw-away e-mail. Nobody photographs own skin.
- Records use codes P1–P5; no names, no video of faces. Test accounts are deleted after the session.

## 3. Conditions

| Item | Value |
|---|---|
| Build | Commit and app version written in the log |
| Device | One Android phone, same for all; model and OS version written in the log |
| Network | Same Wi-Fi as the demo server (hosting is a later item, PB-07) |
| Session | About 20 minutes, one participant and one moderator |

## 4. Tasks

| # | Task as read to the participant | Success | Requirement |
|---|---|---|---|
| T1 | Choose your language and create an account | Account created without help | FR-01, FR-08 |
| T2 | Check the prepared photo with the app | Result screen opened | FR-02, FR-03 |
| T3 | Tell me in your own words what this screen says and what you would do next | Says it is not a diagnosis **and** mentions a doctor | FR-04, FR-06, FR-07 |
| T4 | Find this result again and delete it | Record gone from History | FR-05, FR-11 |
| T5 | Delete your account | Back on the sign-in screen | FR-11 |

The moderator does not explain the screens. Help is given only after two minutes without progress, and the task then counts as "with help".

## 5. Measures and targets

| Measure | Target | Note |
|---|---|---|
| Participants who finish all tasks without help | ≥ 4 of 5 | Primary |
| Participants who pass T3 | 5 of 5 | A single failure opens risk R-02 |
| Time per task | Reported, no target | First measurement, no earlier version |
| SUS questionnaire | Reported per person | n = 5 is descriptive, no average claim |
| Findings | Severity 1–4 (4 = blocks the task) | Severity 3–4 go to PB-12 |

## 6. Language review (PB-05)

One native speaker for Kazakh and one for Russian read all strings in `mobile/lib/l10n/strings.dart` and the texts in `config/classes.json`. Order of attention: disclaimer, recommendation, consent, urgent signs, then the rest. Each comment is logged with key, old text, new text and reason.

## 7. Logs to fill

| Code | Date | Language | T1 | T2 | T3 | T4 | T5 | SUS | Notes |
|---|---|---|---|---|---|---|---|---|---|
| P1 | | | | | | | | | |
| P2 | | | | | | | | | |
| P3 | | | | | | | | | |
| P4 | | | | | | | | | |
| P5 | | | | | | | | | |

| String key | Language | Old text | New text | Reason | Reviewer |
|---|---|---|---|---|---|
| | | | | | |
