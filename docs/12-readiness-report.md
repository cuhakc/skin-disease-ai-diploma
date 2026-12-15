# 12 — Readiness pre-defence report (December 2026)

Stage: **«Этап оценки готовности ДП» (December–January)**, AITU guidelines, Table 4.1, column "Дипломный проект".
Repository version: tag `v0.2.0-readiness`. Team: Sultan Agibaev (backend), Arman Myrzakeldy Uly (ML), Almukhammed (mobile). Supervisor: Akerke Akanova.

> Decision support only. The system does not provide a medical diagnosis.

## 1. Checklist against Table 4.1 of the guidelines

| Required for this stage | Status | Evidence |
|-------------------------|--------|----------|
| Main system structure developed according to the approved architecture | Done | `backend/`, `mobile/`, `ml/`; component and deployment diagrams match the code (`docs/06`) |
| Functional and non-functional requirements clearly formulated, concrete and documented | Done | `docs/05` v1.0: FR-01…FR-15, NFR-01…NFR-07 with measurable criteria, verification method, owner, status and tests |
| Design diagrams (UML, ER, architecture, …) | Done | 10 PlantUML diagrams with PNG/SVG: context, use case, component, deployment, 2 sequence, class, ER, state, activity (`diagrams/`, explained in `docs/06`) |
| Main user scenarios and interfaces implemented | Done | 6 screens in Flutter (`docs/07`, `docs/screenshots/`); 11 REST endpoints (`docs/api/README.md`) |
| Core functionality implemented | Done | register with consent → upload photo → model result with probabilities, recommendation, disclaimer → history → delete |
| Demonstration of an intermediate version | Ready | Demo script in section 4; screenshots from the running system |
| Justification of chosen technologies | Done | `docs/04`: 5 decisions with weighted criteria, all locked |
| Version control, tracker, documentation (section 2.5.2) | Done | Task branches merged per owner, commits under own identity; YouTrack tasks DIP-19…DIP-40 (Git IDs DIP-14…DIP-35) with result, assignee, priority, due date, definition of done, evidence, status (`docs/09`, `docs/youtrack/`); README, deployment guide, API description, licences, limitations, test materials, release tag |
| Testing (section 2.5.3) | Done for this stage | `docs/08` test report: 31 test cases; backend 37 tests (SQLite + PostgreSQL, 92 % coverage), mobile 16, ML 8 |
| Academic integrity, AI disclosure (section 3.2) | Done | `docs/11-ai-usage.md`; new references verified (`docs/02`) |

## 2. Engineering contribution per member

| Member | Implemented in this stage | Git task IDs (YouTrack = +5) | Commits |
|--------|---------------------------|----------|---------|
| Sultan Agibaev | FastAPI backend (auth with consent, upload validation with EXIF stripping, owner-only access, deletion, localisation, rate limiting), PostgreSQL schema and migration, Docker/Compose, backend tests, architecture v1.0 and 6 diagrams, requirements v1.0, OpenAPI v0.2.0, test report, latency measurement, readiness report | DIP-14…DIP-20, DIP-32 | `git log --author=agibaevboysultan` |
| Arman Myrzakeldy Uly | Dataset preparation and de-duplication, lesion-level split, baseline, fine-tuned and calibrated MobileNetV3-Large, evaluation with confidence intervals, ONNX export and integration contract, model card, ML diagram, new references | DIP-21…DIP-24 | `git log --author=thefraze2007` |
| Almukhammed | Flutter app: API client, secure session, 6 screens, photo-quality check, RU/KK/EN, widget tests, mobile framework scoring, UX document, screenshots, supervisor letter | DIP-26…DIP-30 | `git log --author=amantaialmukhammed` |

## 3. Intermediate results

### 3.1 Model (HAM10000, lesion-level test split, n = 1,431 images, used once)

| Metric | Baseline: frozen features + logistic regression | Fine-tuned MobileNetV3-Large (deployed) |
|--------|------------------|------------------------------|
| Balanced accuracy | 0.599 (95 % CI 0.541–0.660) | **0.666** (0.601–0.731) |
| Macro F1 | 0.497 (0.438–0.542) | **0.599** (0.537–0.646) |
| Macro AUROC | 0.907 (0.881–0.928) | 0.897 (0.858–0.930) |
| High-risk recall / specificity, top-1 class | 0.746 / 0.814 | 0.760 / 0.815 |
| High-risk sensitivity / specificity, referral rule (t = 0.35 chosen on validation) | — | **0.839 / 0.749** |
| Melanoma recall / precision | 0.509 / 0.332 | 0.566 / 0.337 |
| Calibration (ECE, top-1) | 0.055 | 0.017 after temperature scaling |

Reading: fine-tuning improves balanced accuracy and macro F1; macro AUROC is not better than the baseline, and the high-risk recall CIs of both models overlap. The referral rule raises high-risk sensitivity from 0.76 to 0.84 at the cost of specificity, which suits referral-oriented decision support. These are benchmark numbers on dermatoscopic images, not clinical performance.

Details, per-class table, confusion matrix and threshold table: `ml/reports/REPORT.md`.

### 3.2 Server latency (NFR-01)

| Input | Requests | Median | p95 | Max |
|-------|----------|--------|-----|-----|
| HAM10000 test JPEG 320×240, 17–24 KB | 30 | 0.017 s | 0.028 s | 0.047 s |
| Phone-size JPEG 4000×3000, 2.5–2.6 MB (upscaled test images with added noise) | 30 | 0.233 s | 0.250 s | 0.331 s |

Conditions: `backend/scripts/measure_latency.py`, sequential requests over loopback on the 2-vCPU VM, Uvicorn single worker, SQLite, model `mnv3l-ham7-v0.1`; time includes upload parsing, decoding, EXIF stripping, inference, file write and DB insert. NFR-01 server criterion (p95 ≤ 2 s for 1–3 MB) is met **under these conditions**; network transfer from a phone is not included (TBC). Model-only latency: median 5.5 ms.

### 3.3 Software quality

| Check | Result |
|-------|--------|
| Backend tests | 37/37 passed on SQLite and on PostgreSQL 16; coverage 92 % |
| Mobile | `flutter analyze`: no issues; 16/16 tests passed |
| ML | 8/8 tests passed; ONNX vs PyTorch parity max |Δp| = 2.1e-06 |
| Lint / contract | `ruff`: no issues; OpenAPI v0.2.0 valid |

## 4. Demonstration script (≈ 5 minutes)

1. `docker compose up --build -d`; open `http://localhost:8000/health` → `"inference": "ready"`, model version `mnv3l-ham7-v0.1`.
2. Start the app (`flutter run`), switch the language (RU → KK → EN) on the sign-in screen.
3. Try to register without ticking consent → button disabled (FR-01); tick it → account created.
4. Analyze: pick a photo → quality warning if dark/blurry → result with disclaimer, top class, risk chip, recommendation and 7 probability bars (FR-04, FR-06, FR-07).
5. History → open the record → delete it (FR-05, FR-11).
6. About AI → limitations and class list (FR-09). Profile → delete account (FR-11).
7. Swagger UI `http://localhost:8000/docs`: show 413/415/422 by uploading a wrong file; show a 404 for another user's record.
8. Show `ml/reports/REPORT.md`, the diagrams and the YouTrack board.

## 5. Limitations and next steps (not hidden)

Task IDs in this report are Git IDs; YouTrack issue = Git ID + 5.


| Limitation | Impact | Next step (YouTrack) |
|------------|--------|----------------------|
| Model trained and tested on **dermatoscopic** images; users take ordinary phone photos | Real-world accuracy is unknown and expected to be lower [14] | Evaluate on clinical/phone images and by skin tone with Fitzpatrick 17k / DDI (DIP-25) |
| HAM10000 skin tones are mostly light; no skin-tone labels | Possible performance gap on darker skin [7], [9] | DIP-25 |
| No patient ID in HAM10000 | Lesion-level split cannot exclude two lesions of one patient across subsets | Stated in `ml/reports/REPORT.md` |
| Acceptance thresholds for recall and the 0.5 low-confidence threshold are not approved | Cannot claim the model "meets" NFR-04 yet | Supervisor question 2 (DIP-33) |
| KK/RU texts not reviewed by native speakers; no usability test | Wording quality unverified | DIP-31 |
| Server-side inference; no HTTPS hosting yet | Survey: 11/20 preferred on-device processing | DIP-34, DIP-35 |
| AI tools used for implementation | Members must be able to explain all code | `docs/11`; code walkthrough before the pre-defence |
