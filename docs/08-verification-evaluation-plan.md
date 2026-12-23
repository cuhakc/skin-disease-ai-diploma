# 08 — Verification and evaluation plan

**Status (December 2026):** plan from October kept; **test report added** (section "Test report — readiness stage"): automated API, mobile and ML tests with results, and the first measured model results. **No fake metrics:** every number below comes from a logged run. Numeric acceptance thresholds for the model are still to be agreed with the supervisor.

**Assessment use:** how the model, API, and UI will be checked (including leakage-aware splits and phone-photo evaluation).

## Instructions

Plan tests before implementation. Record datasets, split rules, and measurement conditions. Never paste unpublished “results”.

## Model evaluation

Updated by Arman, 24 October 2026. No results are reported. Numeric thresholds stay TODO; section "Threshold dependencies" lists what they depend on. Requirement link: NFR-04, FR-04.

### Datasets

| Ref | Dataset | Image type | Licence / terms | Patient or lesion ID | Skin-tone label | Role |
|-----|---------|-----------|-----------------|----------------------|-----------------|------|
| [3] | HAM10000 (10,015 images, 7 categories, pigmented lesions) | Dermatoscopic | Non-commercial per the Harvard Dataverse page (see `docs/02`); exact licence TODO(Arman) | TODO(Arman): confirm in the metadata file | No | Candidate training and evaluation data |
| [7] | Fitzpatrick 17k (16,577 images, 114 conditions) | Clinical, from two online atlases | CC BY-NC-SA 3.0 (GitHub README); images are downloaded from their original source URLs listed in the CSV | TODO(Arman): confirm | Yes (Fitzpatrick) | Candidate data and skin-tone-stratified evaluation |
| [9] | DDI (656 pathologically confirmed images, diverse skin tones) | Clinical | TODO(Arman): check access terms | TODO(Arman): confirm | Yes | Small benchmark for skin-tone evaluation, not for training volume |

Known mismatch: [3] is dermatoscopic and pigmented-lesion only, while users will upload ordinary phone photos [3], [7]. Reviews also report lower performance on smartphone images than in specialist settings, and lower performance on Fitzpatrick IV–VI [14]. The plan below is designed around these two risks.

### Plan

| Topic | Plan | Status |
|-------|------|--------|
| Class list | Map each dataset's labels to one project class list (planned 5–10 classes). Classes that cannot be mapped are excluded, not merged silently. | List TODO(Arman), pending supervisor (`docs/10`) |
| Metrics | Per-class recall (sensitivity), precision, F1; confusion matrix; macro and balanced accuracy; specificity for high-risk classes; AUROC per class (one-vs-rest) with bootstrap confidence intervals taken over patients; calibration (reliability curve, ECE) because probabilities are shown to the user (FR-04). Accuracy is never reported alone because of class imbalance. | Thresholds TODO |
| Primary metric | Recall for high-risk classes. A missed high-risk lesion is the costly error. Specificity is reported next to it to show the cost (unnecessary referrals). | High-risk list TODO(Arman) with supervisor or medical expert |
| Split | Patient-level split into train, validation and test: all images of a patient go to one subset. If a dataset has no patient ID, use the lesion ID (applied: HAM10000 has only lesion IDs). If it has neither, the leak-free guarantee is impossible: state this as a limitation and label that dataset's test numbers accordingly. Split first, merge datasets after. Fixed seed; split files stored in the repository. | Protocol written; apply when data is downloaded |
| Test discipline | Test set used once per reported experiment; hyperparameters chosen on validation only. Every reported number records code commit, seed, split file and date. | Rule |
| Baseline | A simple baseline (for example a linear classifier on features of a frozen pretrained backbone) is compared with the fine-tuned compact CNN chosen in `docs/04`, to show what fine-tuning adds. | Baseline definition TODO |
| Class imbalance | Report per-class numbers; use weighted loss or resampling and say which. | TODO |
| Phone photos | Evaluate the final model on a separate set of real smartphone photos and report it separately from the benchmark test. Source of images: TODO (public clinical or phone-photo data, or volunteers with written consent). No photos of identifiable people are stored; no data from minors. Also measure how many photos the app rejects for blur, lighting or distance (TODO: measure). | Collection protocol and ethics TODO |
| Skin-tone reporting | Report metrics by Fitzpatrick group where labels exist ([7], [9]); at least I–III versus IV–VI, as in [14]. | Planned |
| On-device measurements | Model size, latency on at least one mid-range phone, and recall before and after compression (links to deployment decision in `docs/04`). | TODO: measure |
| Explainability check | If Grad-CAM [2] is shown on the result screen, check on a sample of images that highlighted regions are on the lesion, and report failures. | Planned |

### Results (15 December 2026, Arman)

Applied to HAM10000 [3] only; Fitzpatrick 17k [7] and DDI [9] are planned (DIP-25). Full report: `ml/reports/REPORT.md`; raw numbers: `ml/reports/*.json`.

| Plan item | What was done |
|-----------|---------------|
| Class list | 7 HAM10000 classes (`config/classes.json`); high risk = mel, bcc, akiec. Supervisor approval pending |
| Split | Lesion-level stratified split (no patient ID in HAM10000), seed 42, committed in `ml/splits/` |
| Baseline | Frozen ImageNet MobileNetV3-Large features + logistic regression (C on validation) |
| Model | MobileNetV3-Large fine-tuned 10 epochs at 192 px; epoch 4 selected on validation; temperature 0.890 |
| Imbalance | Class weights ∝ 1/√frequency in the loss; baseline `class_weight=balanced` |
| Test discipline | Test split evaluated once per experiment, after selection |

| Test metric (n = 1,431) | Baseline | Fine-tuned |
|-------------------------|----------|-----------|
| Balanced accuracy | 0.599 | 0.666 |
| Macro F1 | 0.497 | 0.599 |
| Macro AUROC | 0.907 | 0.897 |
| High-risk recall (top-1) | 0.746 | 0.760 |
| High-risk specificity (top-1) | 0.814 | 0.815 |
| ECE (top-1) | 0.055 | 0.017 |

Referral rule (FR-15): t = 0.35 chosen on validation for ≥ 0.85 validation sensitivity; on test sensitivity 0.839, specificity 0.749, 36.5 % of photos flagged.

Not done yet: phone-photo set, skin-tone stratification, on-device size/latency on a phone, Grad-CAM check, several seeds.

### Threshold dependencies

No numeric target is fixed. The recall threshold for high-risk classes and the decision threshold for the "see a specialist" recommendation depend on:

1. Intended use: decision support and referral, not diagnosis, which favours recall over precision.
2. Cost of a missed high-risk lesion versus an unnecessary referral. This is a clinical judgement to agree with the supervisor or a medical expert, not a technical one.
3. Class prevalence in the training data versus the real user population.
4. The class list and which classes count as high-risk.
5. Literature context, not targets: unreliable results of consumer apps [6], and the gap between smartphone and specialist settings [14].
6. What the model reaches on the phone-photo set, not only on the benchmark test set.
7. Calibration quality, because probabilities are shown.
8. Quality loss from on-device compression.

TODO(team): fix numbers after the first measured baseline and the supervisor's reply.

## API / UI test plan

| Area | What will be tested | Method |
|------|---------------------|--------|
| Auth and consent | Register/login; persist consent type, policy version, and grant timestamp; reject false consent with HTTP 422 | Automated API and storage tests |
| Upload | JPEG/PNG; draft 10 MB limit (TODO confirm); clear errors for unsupported, over-limit, invalid, or unreadable images | Automated API tests |
| Access control | User A cannot read user B history or detail; foreign or missing record IDs return 404 | Automated API tests |
| Class catalogue | `GET /classes` returns configured names and risk level; taxonomy and risk vocabulary remain TODO | API schema and integration review |
| Profile | `GET /users/me` returns the authenticated user's profile; unauthenticated request returns 401 | Automated API tests |
| History | List and retrieve only the authenticated user's records | Automated API tests |
| Deletion | `DELETE /diagnoses/{id}` and `DELETE /users/me` make the associated records and images inaccessible; physical deletion timing TODO | API and storage integration tests |
| Health | `GET /health` is the technical availability probe; target and observation window TODO | Probe check and availability measurement |
| Disclaimer | Present on every diagnosis API response and result screen | Automated API test and UI check |

## Measurement conditions

TODO: device list, lighting, distance, image resolution, software versions. Empty until defined.

## Acceptance for diploma (software)

TODO(team): distinguish “works as decision support demo” from any clinical claim. Clinical validation is **out of scope** unless a sourced protocol exists.


## Test report — readiness stage (15 December 2026)

### Environment

| Item | Value |
|------|-------|
| Host | Cloud VM, Linux x86-64, 2 vCPU, 8 GB RAM, no GPU |
| Backend | Python 3.13, FastAPI 0.168, SQLAlchemy 2.1, pytest 9.1; databases: SQLite (default) and PostgreSQL 16.11 |
| Mobile | Flutter 3.50.3, Dart 3.14.3, `flutter test` (widget tests with a fake HTTP backend) |
| ML | PyTorch 2.15 (CPU), timm 1.0.32, scikit-learn 1.9.1, ONNX Runtime 1.29 |

### Summary

| Suite | Command | Tests | Result | Notes |
|-------|---------|-------|--------|-------|
| Backend unit + integration | `cd backend && pytest --cov=app` | 37 | 37 passed | statement coverage **92 %** (679 statements, 52 missed) |
| Backend on PostgreSQL 16 | `TEST_DATABASE_URL=postgresql+psycopg://… pytest` | 37 | 37 passed | same suite, real PostgreSQL |
| Migration | `alembic upgrade head && alembic check` on PostgreSQL 16 | — | OK | no drift between models and migration |
| Backend lint | `ruff check .` | — | no issues | |
| Mobile | `flutter analyze && flutter test` | 16 | 16 passed | analyzer: no issues |
| ML unit tests | `cd ml && pytest` | 8 | 8 passed | split leakage, metrics, ECE, bootstrap, preprocessing parity |
| OpenAPI | `openapi-spec-validator docs/api/openapi.yaml` | — | valid | |

### Test cases (requirement → test → expected → actual)

| TC | Requirement | Pre-condition / input | Expected | Actual | Automated test |
|----|-------------|-----------------------|----------|--------|----------------|
| TC-01 | FR-01 | register with consent=true | 201; user + consent row with type, policy version, timestamp; password stored as Argon2id | as expected | `test_register_stores_user_and_consent` |
| TC-02 | FR-01 | register with consent=false | 422 `consent_required`; no user row | as expected | `test_register_without_consent_is_rejected_422` |
| TC-03 | FR-01 | same e-mail in other case | 409 `email_taken` | as expected | `test_register_duplicate_email_409_case_insensitive` |
| TC-04 | FR-01 | wrong password; unknown e-mail | 401 `invalid_credentials` for both | as expected | `test_login_wrong_password_and_unknown_user_401` |
| TC-05 | FR-01, NFR-06 | expired token; token signed with another key | 401 | as expected | `test_expired_token_rejected`, `test_token_signed_with_other_key_rejected` |
| TC-06 | FR-01 (UI) | registration form without consent | "Create account" disabled; enabled after ticking | as expected | widget: `register requires consent` |
| TC-07 | FR-02 | JPEG and PNG upload | 201 | as expected | `test_upload_returns_full_result_with_disclaimer`, `test_png_accepted` |
| TC-08 | FR-02 | GIF declared as GIF; GIF declared as JPEG | 415 | as expected | `test_unsupported_type_415`, `test_declared_jpeg_but_actually_gif_415` |
| TC-09 | FR-02 | random bytes; empty file; 10×10 px | 422 `invalid_image` | as expected | `test_garbage_bytes_422`, `test_empty_file_422`, `test_too_small_image_422` |
| TC-10 | FR-02 | file larger than the limit | 413 `payload_too_large` | as expected | `test_over_limit_413` |
| TC-11 | NFR-02 | JPEG with EXIF Make + GPS | stored image has no EXIF | as expected | `test_exif_and_gps_are_stripped` |
| TC-12 | FR-03 | model not loaded | 503 `inference_unavailable` | as expected | `test_inference_unavailable_503` |
| TC-13 | FR-04, FR-06, FR-07 | valid upload | 7 probabilities summing to 1; predicted class = arg-max; recommendation non-empty; disclaimer present | as expected | `test_upload_returns_full_result_with_disclaimer` |
| TC-14 | FR-12 | top probability 0.45, high-risk sum 0.10 | `low_confidence=true`, "not confident" recommendation; app shows chip | as expected | `test_low_confidence_gives_stronger_recommendation`; widget `low-confidence result is labelled` |
| TC-31 | FR-15 | top class nv 0.60 with mel+bcc = 0.38; second case high-risk sum 0.15 | first: high-risk recommendation, `high_risk_probability` 0.38; second: benign wording | as expected | `test_referral_rule_overrides_benign_top_class`, `test_benign_result_below_referral_threshold` |
| TC-15 | FR-13, NFR-05 | `Accept-Language: ru-RU`, `kk` | Russian / Kazakh disclaimer | as expected | `test_localised_wording` |
| TC-16 | FR-05 | user A 3 uploads, user B 1 upload | A sees exactly own 3, newest first; paging works; limit=0 → 422 | as expected | `test_history_lists_only_own_records_newest_first` |
| TC-17 | FR-05, NFR-02 | B requests A's record / image / delete; random UUID | 404 for all; A's record intact | as expected | `test_foreign_and_missing_records_return_404` |
| TC-18 | FR-11 | delete one record | 204; record 404; image file removed | as expected | `test_delete_record_removes_row_and_file`; widget `history … deletion` |
| TC-19 | FR-11 | delete account with 2 records | 204; token → 401; users/consents/records tables empty; no files | as expected | `test_delete_account_removes_everything`; widget `account deletion signs the user out` |
| TC-20 | FR-09 | GET /classes | 7 classes, 3 languages, risk high = {mel, bcc, akiec} | as expected | `test_classes_catalogue` |
| TC-21 | FR-10 | GET /users/me without / with token | 401 / 200 own profile | as expected | `test_users_me_*` |
| TC-22 | NFR-03 | GET /health without token | 200, status ok, inference state | as expected | `test_health_is_public` |
| TC-23 | NFR-06 | 5 wrong logins with limit 3 | 401, 401, 401, 429, 429 + `Retry-After` | as expected | `test_login_rate_limit` |
| TC-24 | NFR-06 | any response | `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY` | as expected | `test_security_headers` |
| TC-25 | FR-08 | strings in RU, KK, EN | identical key sets, no empty strings | as expected | `strings_test.dart` |
| TC-26 | FR-08 | switch language to Kazakh in Profile | tab labels change to Kazakh | as expected | widget `history empty state, then language switch` |
| TC-27 | FR-14 | very dark image; flat image; textured image | dark → warning; flat → blur warning; textured → no warning | as expected | `photo_quality_test.dart` |
| TC-28 | — (session) | stored token expired on app start | token removed; sign-in screen | as expected | widget `expired token on start falls back to sign-in` |
| TC-29 | NFR-04 | committed split files | 10,015 images; no lesion in two subsets | as expected | `ml/tests/test_ml.py::test_committed_split_files_have_no_lesion_overlap` |
| TC-30 | NFR-04 | training vs server preprocessing | max difference < 0.05 per pixel after normalisation; ONNX vs PyTorch probability difference reported by the exporter | as expected | `test_eval_transform_matches_backend_numpy_preprocessing`; `ml/reports/export_report.json` |
| TC-32 | FR-03, FR-04, FR-15, NFR-01 | **PA2, 22 Dec 2026:** real ONNX model instead of the mock | checksum and class order match; valid, deterministic distribution; missing model or class mismatch detected; upload returns a consistent result | as expected | `test_onnx_engine.py` (7 tests) |

### PA2 run, 22 December 2026

Backend 44/44 on SQLite and PostgreSQL 16, coverage 97 % (`OnnxEngine` 100 %, before 30 %); ML 8/8; ruff clean. Flutter tests were not repeated. Latency: 30 sequential requests, 1.5 MB synthetic 4000×3000 JPEG, loopback, 2 vCPU, SQLite: median 0.162 s, p95 0.178 s, max 0.221 s.

Planned: TC-33 (FR-16), TC-34 (NFR-04 on clinical photos), TC-35 (FR-17), TC-36 (usability), TC-37 (NFR-08), TC-38 (NFR-09). Protocol for TC-34: `docs/pa2/evaluation-protocol.md`.

Not automated yet: end-to-end test on a physical phone (manual demo, see `docs/12`), usability test (DIP-31), availability over time (DIP-35).

### Measurement conditions (NFR-01)

Server-side latency is measured with `backend/scripts/measure_latency.py`: 30 sequential requests from the same host (loopback), Uvicorn single worker, SQLite, ONNX Runtime CPU with 2 threads on the 2-vCPU VM, model `mnv3l-ham7-v0.1`. Two inputs: HAM10000 test JPEGs 320×240 (17–24 KB) and phone-size JPEGs 4000×3000 (2.5–2.6 MB, upscaled test images with added noise to reach realistic file size).

| Input | Median | p95 | Max |
|-------|--------|-----|-----|
| 320×240, 17–24 KB | 0.017 s | 0.028 s | 0.047 s |
| 4000×3000, 2.5–2.6 MB | 0.233 s | 0.250 s | 0.331 s |

NFR-01 server criterion (p95 ≤ 2 s for 1–3 MB) is met under these conditions. Phone-side and mobile-network latency are not measured yet.
