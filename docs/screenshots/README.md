# Screenshots of the running system (15 December 2026)

Taken from the Flutter **web** build of `mobile/` (phone-sized viewport 412×915, scale 2) connected to the backend running locally with the real model `mnv3l-ham7-v0.1` (ONNX Runtime). Script: Playwright, steps listed below. The Android/iOS builds use the same Dart code.

Test images: the first test-split image of class `mel` (`ISIC_0024481`) and of class `nv` (`ISIC_0024319`) from HAM10000 [3] (public, de-identified, CC BY-NC 4.0) — chosen by position in `ml/splits/ham10000_test.csv`, not by result. Both happened to be classified correctly; the overall error rates are in `ml/reports/REPORT.md` (e.g. melanoma recall 0.57 on the test split).

| File | Screen | Requirement |
|------|--------|-------------|
| 01_login_ru | Sign-in with disclaimer, language menu | FR-01, FR-07, FR-08 |
| 02_register_consent_off_ru | Registration, consent not ticked → button disabled (input validation shown for the e-mail field) | FR-01 |
| 03_register_consent_on_ru | Consent ticked → button enabled | FR-01 |
| 04_capture_ru | Capture: tips, camera / gallery, privacy reminder | FR-02 |
| 05_preview_ru | Photo selected, ready to analyse | FR-02, FR-14 |
| 06_result_0_ru, 07_result_0_probabilities_ru | Result for the `mel` image: disclaimer, high-risk chip, recommendation, 7 probabilities | FR-04, FR-06, FR-07 |
| 06_result_1_ru, 07_result_1_probabilities_ru | Result for the `nv` image | FR-04, FR-06, FR-07 |
| 08_history_ru, 12_history_kk, 14_history_en | History in RU / KK / EN, high-risk icon | FR-05, FR-08 |
| 09_help_ru, 13_help_kk | About AI: limitations, urgent signs, class list | FR-09, NFR-05 |
| 10_profile_ru, 11_profile_kk | Profile: language switch, sign out, delete account | FR-08, FR-10, FR-11 |
