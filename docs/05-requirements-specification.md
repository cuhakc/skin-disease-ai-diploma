# 05 — Requirements specification

**Version:** 1.1 (PA2, 22 December 2026). Previous versions: 1.0 (tag `v0.2.0-readiness`), 0.1 draft (tag `prob-period-1`).
**Status:** requirements are fixed for implementation and verified by the automated tests listed below. Supervisor approval is pending (see `docs/10`). Values that still need a supervisor or clinical decision are marked **TBC** with the reason.

**Assessment use:** FR/NFR with MoSCoW priority, measurable acceptance criteria, verification method, owner, implementation status and evidence.

## Changes v1.0 → v1.1 (PA2)

| Change | Reason |
|--------|--------|
| FR-16 (not a skin lesion) added | PoC run on 22 December 2026: a synthetic noise picture was classified as `bcc` with probability 0.357 |
| FR-17 (withdraw consent, object to automated processing) added | Law 94-V, Art. 19-1; `consents.revoked_at` exists but is unused |
| NFR-08 (data location) and NFR-09 (AI transparency) added | Law 94-V, Art. 12; Law 230-VIII (`docs/pa2/standards-check.md`) |
| NFR-04: target ≥ 0.80 high-risk sensitivity on the HAM10000 test split | Same value as PA1 objective O2; supervisor approval pending |

The new requirements are proposals until the supervisor replies (`docs/10`). Remaining work: `docs/pa2/backlog.csv`.

## Changes since v0.1

| Change | Reason |
|--------|--------|
| Upload limit fixed at 10 MB = 10,000,000 bytes (decimal) | v0.1 asked to confirm unit; decimal matches the OpenAPI `x-draftMaxBytes` value |
| Class taxonomy fixed to the 7 HAM10000 categories; `mel`, `bcc`, `akiec` = high risk | Taxonomy was TODO; this is the only taxonomy for which labelled data are available to the team (`config/classes.json`). Clinical review TBC |
| FR-12 (low-confidence result) added | The result must not look certain when the model is not; derived from FR-06 and literature [6], [15] |
| FR-13 (localised API wording) added | Disclaimer and recommendation must appear in RU/KK/EN (NFR-05) |
| FR-14 (photo-quality warning) added | UX Screen 2 state "too dark / blurry"; evaluation plan in `docs/08` |
| FR-15 (high-risk referral rule) added | Top-1 class alone gave high-risk recall 0.760 on test; the sum-of-probabilities rule with a validation-chosen threshold gives 0.839 (`ml/reports/REPORT.md`) |
| NFR-06 (security controls), NFR-07 (maintainability / test coverage) added | Security table in `docs/06` and pre-defence requirement for test materials |
| JWT lifetime fixed at 60 minutes | v0.1 TODO |

## In-scope

Mobile photo capture/upload, authentication with consent, preliminary classification, result with class probabilities, history, deletion of a result or the whole account, specialist-referral recommendation, medical disclaimer, UI in RU/KK/EN, class catalogue.

## Out of scope

Definitive diagnosis, treatment or prescription advice, emergency triage, clinical validation claims, specialist accounts or telemedicine, payments.

## Actors

| Actor | Description |
|-------|-------------|
| App user | Adult (18+) who photographs/uploads a skin image and views a preliminary result |
| Specialist | Healthcare professional whom the user is advised to consult; outside the system |
| System | Flutter app, FastAPI backend, ONNX classification model, PostgreSQL |

## Functional requirements

Status: **Done** = implemented and covered by an automated test; **Partial** = implemented, part of the criterion still open.

| ID | Description | Priority | Acceptance criterion (measurable) | Verification | Owner | Status / evidence |
|----|-------------|----------|-----------------------------------|--------------|-------|-------------------|
| FR-01 | Registration and login with explicit data-processing consent | Must | Registration requires `consent_data_processing=true`; consent type, policy version and timestamp are stored; `false` → HTTP 422 `consent_required`; duplicate e-mail (case-insensitive) → 409; valid credentials → JWT; invalid → 401. In the app the "Create account" button is disabled until consent is ticked. | API tests `test_auth.py`; widget test "register requires consent" | Sultan / Almukhammed | Done |
| FR-02 | Capture or select and upload a skin photo | Must | JPEG and PNG accepted; > 10,000,000 bytes → 413; other declared type or a file whose real format is not JPEG/PNG → 415; unreadable, empty or < 32×32 px → 422. App offers camera and gallery and blocks files > 10 MB before upload. | `test_diagnoses.py` (7 upload tests); capture screen | Almukhammed / Sultan | Done |
| FR-03 | Analysis request for an uploaded photo | Must | Valid request → HTTP 201 with a result produced by the loaded model; model not loaded → 503 `inference_unavailable`. | `test_upload_returns_full_result_with_disclaimer`, `test_inference_unavailable_503`; manual demo with the ONNX model (`docs/12`) | Sultan / Arman | Done |
| FR-04 | Result includes one predicted class and a probability for every class | Must | Response has `predicted_class` = arg-max of `probabilities`; `probabilities` has exactly the 7 configured codes and sums to 1 ± 0.001. App shows all classes as bars sorted by probability. | `test_upload_returns_full_result_with_disclaimer`; widget test "result screen" | Arman / Sultan / Almukhammed | Done |
| FR-05 | User sees own history and one record | Must | `GET /diagnoses` returns only own records, newest first, with `limit` 1–100 and `offset`; `GET /diagnoses/{id}` for a foreign or missing ID → 404. | `test_history_lists_only_own_records_newest_first`, `test_foreign_and_missing_records_return_404`; widget test "history" | Sultan / Almukhammed | Done |
| FR-06 | Every result includes a specialist recommendation | Must | `recommendation` is non-empty and depends on risk level (high / low) or low confidence. | API tests; widget test | Sultan / Almukhammed | Done. Final medical wording TBC (supervisor / medical expert) |
| FR-07 | Every diagnosis response and result view shows the medical disclaimer | Must | Every `Diagnosis` JSON has `disclaimer`; Result, History detail, Capture and Help screens show the disclaimer banner. | API tests; widget test (`Key('disclaimer')`) | Sultan / Almukhammed | Done |
| FR-08 | UI in Russian, Kazakh and English | Must | User can switch RU/KK/EN on the login screen and in Profile; the choice is saved; every UI string exists in all three languages. | `strings_test.dart` (key parity); widget test "language switch to Kazakh" | Almukhammed | Partial: native-speaker review of KK/RU texts TBC |
| FR-09 | Class catalogue with names and risk level | Must | `GET /classes` (auth) returns 7 classes with `name_en/ru/kk`, `risk_level` ∈ {high, low}, localised recommendation. | `test_classes_catalogue` | Sultan / Arman | Done. Clinical review of taxonomy TBC |
| FR-10 | User reads own profile | Must | `GET /users/me` → own profile; without valid token → 401. | `test_users_me_*` | Sultan | Done |
| FR-11 | Delete one result or the whole account | Must | `DELETE /diagnoses/{id}` and `DELETE /users/me` → 204; the row(s), consents and image file(s) are removed immediately; afterwards the record returns 404 and the token returns 401. | `test_delete_record_removes_row_and_file`, `test_delete_account_removes_everything`; widget tests | Sultan / Almukhammed | Done (hard delete). Backup retention TBC when hosting is chosen |
| FR-12 | Low-confidence result is flagged | Should | If the top probability is < 0.5, `low_confidence=true`, the recommendation tells the user not to rely on the result, and the app shows a "Low confidence" chip. | `test_low_confidence_gives_stronger_recommendation`; widget test | Sultan / Almukhammed | Done. Threshold 0.5 is a draft value TBC after phone-photo evaluation |
| FR-13 | Localised disclaimer and recommendation from the API | Should | `Accept-Language: ru` / `kk` / other → wording in RU / KK / EN. | `test_localised_wording`, `test_pick_language` | Sultan | Done |
| FR-15 | High-risk referral rule | Should | If P(mel)+P(bcc)+P(akiec) ≥ 0.35, the recommendation uses the high-risk wording even when the top class is benign; the response exposes `high_risk_probability`. Threshold chosen on validation data for ≥ 0.85 validation sensitivity; on test: sensitivity 0.839, specificity 0.749 (`ml/reports/REPORT.md`). | `test_referral_rule_overrides_benign_top_class`, `test_benign_result_below_referral_threshold` | Arman / Sultan | Done. Threshold TBC with supervisor / medical expert |
| FR-16 | Recognise a photo that is not a skin lesion | Should | On ≥ 100 non-skin images, ≥ 90 % get "not recognised" and no class; ≤ 5 % of HAM10000 test images are rejected. | TC-33 (planned) | Arman / Almukhammed | Planned (PB-13, PB-15) |
| FR-17 | Withdraw consent and object to automated processing | Should | Withdrawal sets `revoked_at` and blocks new analyses (403); an objection is stored with a time and answered within 3 working days. | TC-35 (planned) | Sultan / Almukhammed | Planned (PB-10, PB-15) |
| FR-14 | Photo-quality warning before upload | Could | The app warns (does not block) when the photo is too dark (mean luminance < 50/255) or blurry (Laplacian variance < 40). | `photo_quality_test.dart` | Almukhammed | Done. Thresholds are heuristics, not validated |

## Non-functional requirements

| ID | Description | Priority | Acceptance criterion (measurable) | Verification | Owner | Status / evidence |
|----|-------------|----------|-----------------------------------|--------------|-------|-------------------|
| NFR-01 | Response time | Should | Server-side: p95 of `POST /diagnoses` ≤ 2 s for a 1–3 MB JPEG on the demo server (2 vCPU), measured over ≥ 30 requests. End-to-end on a phone over mobile network: target TBC. | Timed script `backend/scripts/measure_latency.py`; result in `docs/12` | Sultan / Arman | Partial: server measured; phone measurement TBC |
| NFR-02 | Data protection | Must | Cross-user access → 404; passwords stored as Argon2id; images stored with random names outside the web root and without EXIF/GPS; secrets only from environment; no passwords/tokens/images in logs. | `test_foreign_and_missing_records_return_404`, `test_exif_and_gps_are_stripped`, `test_register_stores_user_and_consent`; design review `docs/06` | Sultan | Done for implemented controls; legal basis under Law 94-V [12] TBC with supervisor |
| NFR-03 | Availability probe | Should | `GET /health` (no auth) returns `status: ok` and the inference state; used by the Docker health check. Availability target for a hosted deployment TBC. | `test_health_is_public`; Dockerfile `HEALTHCHECK` | Sultan | Partial: probe done; hosted monitoring TBC |
| NFR-04 | Classification quality is reported, with high-risk recall as primary metric | Must | Per-class precision, recall, F1, specificity, AUROC, confusion matrix, ECE, high-risk recall/specificity with bootstrap 95% CI over lesions on a lesion-level test split; compared with a baseline. High-risk sensitivity ≥ 0.80 on the test split (PA1 objective O2; approval by supervisor / medical expert pending). | `ml/reports/REPORT.md` | Arman | Partial: measured on HAM10000 (dermatoscopic); phone-photo evaluation and thresholds TBC |
| NFR-05 | Consistent non-diagnostic wording | Must | Disclaimer and specialist recommendation on every result view and diagnosis response in RU/KK/EN. | API + widget tests, `strings_test.dart` | Team | Done; wording review TBC |
| NFR-06 | Security controls | Must | Login and upload are rate-limited per client IP (defaults 10 and 20 per 60 s → 429 with `Retry-After`); JWT HS256 with 60-min expiry, expired or foreign-key tokens → 401; security headers `X-Content-Type-Options`, `X-Frame-Options`, `Cache-Control: no-store`; CORS restricted to configured origins. | `test_login_rate_limit`, `test_expired_token_rejected`, `test_token_signed_with_other_key_rejected`, `test_security_headers` | Sultan | Done. Limiter is per-instance (documented limitation) |
| NFR-07 | Maintainability and reproducibility | Should | Backend statement coverage ≥ 80 %; `ruff` and `flutter analyze` report no issues; ML results reproducible from committed split files, seed and code commit; one-command start with Docker Compose. | `pytest --cov`, `ruff check`, `flutter analyze`; `docs/deployment.md` | Team | Done (coverage in `docs/08`) |
| NFR-08 | Data location | Must before public release | Database, photos and backups are on servers in Kazakhstan; provider and data-centre address recorded. | TC-37 (planned) | Sultan | Planned (PB-07) |
| NFR-09 | AI transparency | Must before public release | The user is told before the first upload that AI makes the assessment; risk class and technical file are in the repository. | TC-38 (planned) | Sultan / Almukhammed | Partial: Help screen exists (PB-03, PB-15) |

## Traceability

| Requirement | Design artefact | Code | Tests |
|-------------|-----------------|------|-------|
| FR-01 | `sequence-auth.puml`, ER `consents` | `backend/app/routers/auth.py`, `mobile/lib/screens/login_screen.dart` | `test_auth.py`, `widget_flow_test.dart` |
| FR-02, FR-03, FR-12, FR-15 | `sequence-analyze.puml`, `state-diagnosis.puml` | `backend/app/routers/diagnoses.py`, `images.py`, `services.py`; `capture_screen.dart` | `test_diagnoses.py` |
| FR-04, FR-06, FR-07, FR-13, NFR-05 | `class-backend.puml` (`Catalogue`, `to_out`) | `backend/app/services.py`, `catalogue.py`; `result_screen.dart` | `test_diagnoses.py`, `widget_flow_test.dart`, `strings_test.dart` |
| FR-05, FR-11 | `state-diagnosis.puml` | `diagnoses.py`, `users.py`; `history_screen.dart`, `profile_screen.dart` | `test_diagnoses.py`, `widget_flow_test.dart` |
| FR-08 | — | `mobile/lib/l10n/strings.dart` | `strings_test.dart` |
| FR-09 | ER `disease_classes`, `config/classes.json` | `classes.py`, `catalogue.py`; `help_screen.dart` | `test_misc.py` |
| FR-10 | — | `users.py` | `test_auth.py` |
| FR-14 | — | `mobile/lib/util/photo_quality.dart` | `photo_quality_test.dart` |
| NFR-01 | `deployment.puml` | `backend/scripts/measure_latency.py` | measurement in `docs/12` |
| NFR-02, NFR-06 | `docs/06` security table | `security.py`, `rate_limit.py`, `images.py`, `main.py` | `test_auth.py`, `test_misc.py`, `test_diagnoses.py` |
| NFR-03 | `deployment.puml` | `routers/health.py`, `Dockerfile` | `test_health_is_public` |
| NFR-04 | `activity-ml-pipeline.puml` | `ml/skinai/` | `ml/tests/`, `ml/reports/` |

## Review and approval

| Reviewer | Date | Decision / changes |
|----------|------|-------------------|
| Team | December 2026 | v1.0 prepared for the readiness pre-defence |
| Supervisor: Akerke Akanova | TODO | TODO |
