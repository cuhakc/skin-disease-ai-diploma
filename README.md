# Development of a Mobile Application for Disease Diagnosis Using AI Methods (Dermatological Pathologies)

Diploma project, Astana IT University (AITU), Software Engineering, 2026–2027.
A person photographs a skin area in the mobile app; the system returns a **preliminary** AI classification into 7 categories with probabilities, a recommendation to consult a specialist and a medical disclaimer.

> **This is not a medical diagnosis.** The app is decision support only. See the medical disclaimer below.

**Current version:** `v0.2.0-readiness` (readiness pre-defence, December 2026). Previous milestone: tag `prob-period-1` (October 2026).

## Team

| Member | Responsibility | YouTrack | GitHub / Git e-mail |
|--------|----------------|----------|---------------------|
| **Sultan Agibaev** | Backend: architecture, REST API, database, security, deployment; YouTrack admin | `admin` | `cuhakc` / agibaevboysultan@gmail.com |
| **Arman Myrzakeldy Uly** | AI module: data, model training and evaluation, ONNX export | `thefraze2007` | `arman381` / thefraze2007@gmail.com |
| **Almukhammed** | Mobile app: UX, Flutter screens, RU/KK/EN localisation, API integration | `240733` | `almukhammed77` / amantaialmukhammed@gmail.com |
| Supervisor: **Akerke Akanova** | Scientific and organisational supervision | | |

Task tracker: https://cuhakc.youtrack.cloud/projects/DIP (Kanban). Each task has an owner, priority, due date, definition of done and evidence (`docs/09`, `docs/youtrack/`). Readiness-stage tasks are YouTrack DIP-19…DIP-40; branches and commits use Git IDs DIP-14…DIP-35 (YouTrack ID = Git ID + 5).

## Current status

| Part | Status | Evidence |
|------|--------|----------|
| Backend API (FastAPI + PostgreSQL) | All 11 endpoints of the contract implemented; auth with consent, upload validation, EXIF stripping, owner-only access, deletion, rate limiting | `backend/`, 37 tests (SQLite and PostgreSQL), coverage in `docs/08` |
| AI model | MobileNetV3-Large fine-tuned on HAM10000 (lesion-level split), calibrated, exported to ONNX and served by the backend; compared with a frozen-feature baseline | `ml/reports/REPORT.md`, `ml/models/MODEL_CARD.md` |
| Mobile app (Flutter) | 5 screens + profile, RU/KK/EN, works against the real backend | `mobile/`, 16 tests, `docs/screenshots/` |
| Documentation | Requirements v1.0, architecture v1.0 with 10 diagrams, technology decisions locked, test report, readiness report | `docs/` |

Known limitations (not hidden): the model is trained on **dermatoscopic** images, while users send ordinary phone photos — accuracy on phone photos has **not been measured yet** (DIP-25); KK/RU texts need native-speaker review; no usability test yet; HTTPS hosting is planned (DIP-35). Full list: `docs/12-readiness-report.md`.

## Technology stack

| Area | Choice (scored in `docs/04`) |
|------|------------------------------|
| Mobile | Flutter 3.50 / Dart 3.14 |
| Backend | FastAPI, SQLAlchemy 2, Alembic, Pydantic 2, Uvicorn |
| Database | PostgreSQL 16 (SQLite for tests and quick local demo) |
| Security | Argon2id password hashing, JWT (HS256, 60 min), rate limiting |
| ML | PyTorch, timm MobileNetV3-Large, scikit-learn; inference with ONNX Runtime |
| Deployment | Docker, Docker Compose |
| Diagrams | PlantUML (editable sources + PNG/SVG) |

## Quick start

```bash
# 1. Backend + database
cp .env.example .env            # set SECRET_KEY and POSTGRES_PASSWORD
docker compose up --build -d
curl http://localhost:8000/health        # {"status":"ok","inference":"ready",...}
# Swagger UI: http://localhost:8000/docs

# 2. Mobile app (Android emulator)
cd mobile && flutter pub get && flutter run
```

No Docker? On Windows just double-click **`run_demo.bat`**, or open the folder in VS Code and press **F5 → Backend + App (Chrome)**. Details: `docs/deployment.md`.

## Tests

```bash
cd backend && pip install -r requirements-dev.txt && pytest --cov=app && ruff check .
cd mobile && flutter analyze && flutter test
cd ml && pip install -r requirements.txt && pytest
```

## Reproduce the model

```bash
cd ml
python -m skinai.prepare_ham10000 --parquet-dir <dir> --metadata <HAM10000_metadata.csv>
python -m skinai.split            # writes the committed split files (already in ml/splits/)
python -m skinai.baseline
python -m skinai.train --epochs 10 --size 192
python -m skinai.export
```

Details, dataset source and licence: `ml/README.md`.

## Documentation

| # | Document |
|---|----------|
| 00 | [Project proposal](docs/00-project-proposal.md) |
| 01 | [Evidence of relevance (survey n=20)](docs/01-evidence-of-relevance.md) |
| 02 | [Literature review, 19 references](docs/02-literature-review.md) |
| 03 | [Existing systems comparison](docs/03-existing-systems-comparison.md) |
| 04 | [Technology comparison — all decisions locked](docs/04-technology-comparison.md) |
| 05 | [Requirements specification v1.0 (FR-01…14, NFR-01…07)](docs/05-requirements-specification.md) |
| 06 | [Architecture v1.0 and diagrams](docs/06-architecture.md) |
| 07 | [UX / implemented screens](docs/07-ux-prototype.md) |
| 08 | [Verification plan and test report](docs/08-verification-evaluation-plan.md) |
| 09 | [Project management, YouTrack tasks, risks](docs/09-project-management-and-risks.md) |
| 10 | [Supervisor feedback](docs/10-supervisor-feedback.md) |
| 11 | [Use of AI tools (disclosure)](docs/11-ai-usage.md) |
| 12 | [Readiness pre-defence report](docs/12-readiness-report.md) |
| — | [API description](docs/api/README.md), [Deployment guide](docs/deployment.md), [Third-party licences](THIRD_PARTY.md), [Changelog](CHANGELOG.md) |

## Repository layout

```
backend/   FastAPI service, Alembic migrations, tests, Dockerfile
mobile/    Flutter app (Android, iOS, web) and tests
ml/        training/evaluation pipeline (skinai/), splits, reports, exported model
config/    shared class taxonomy and wording (classes.json)
diagrams/  PlantUML sources and PNG/SVG exports
docs/      analysis, design, test and management documents
```

## Medical disclaimer

**This software is intended for preliminary information and decision support only. It does not provide a medical diagnosis, treatment, or emergency advice.** Users should consult a qualified healthcare professional and should not delay seeking care because of an application result. The disclaimer is shown on every result screen and included in every diagnosis API response.

## Licence and data

Code: for academic assessment at AITU; licence to be chosen by the team. The model is trained on HAM10000 [3], which is licensed for non-commercial use (CC BY-NC 4.0 per the Harvard Dataverse record), so the trained model must not be used commercially. Third-party components: `THIRD_PARTY.md`.
