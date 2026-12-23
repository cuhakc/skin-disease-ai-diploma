# 06 — Architecture

**Version:** 1.0 (readiness stage, December 2026). Diagrams now describe the **implemented** system; v0.1 drafts are at tag `prob-period-1`.

**Assessment use:** system context, use cases, component, deployment, sequence, class, ER, state and activity views with editable sources (PlantUML) and exported PNG/SVG; architecture decisions; security and data handling.

## System overview

The system has three parts in one repository:

| Part | Folder | Technology (see `docs/04`) | Owner |
|------|--------|----------------------------|-------|
| Mobile client | `mobile/` | Flutter 3.50 (Dart 3.14), Material 3, `http`, `image_picker`, `flutter_secure_storage` | Almukhammed |
| Backend API | `backend/` | FastAPI, SQLAlchemy 2, Alembic, PostgreSQL 16, Argon2id, PyJWT, Pillow, ONNX Runtime | Sultan |
| ML module | `ml/` | PyTorch, timm (MobileNetV3-Large), scikit-learn, ONNX export | Arman |

Shared configuration: `config/classes.json` is the single source of truth for the 7 class codes, their RU/KK/EN names, risk levels, recommendation texts, disclaimer and the low-confidence threshold. The ML module trains in this class order, the exporter writes it into the model metadata, and the backend refuses to start if the model's classes differ from the config.

## Diagrams

All sources are editable PlantUML in `diagrams/source/`; `make -C diagrams export` regenerates `diagrams/exports/*.png|svg`.

| Diagram (Table 2.3 of the guidelines) | Source | Purpose |
|---------------------------------------|--------|---------|
| System context | `system-context.puml` | System boundary, user, specialist (outside), dataset used offline |
| Use case | `use-case.puml` | 14 user use cases incl. consent, deletion |
| Component / container | `component.puml` | Modules of app, API and ML; storage; model artefact |
| Deployment | `deployment.puml` | Phone, Docker host with `api` and `db` containers, volumes, planned TLS proxy |
| Sequence — analysis | `sequence-analyze.puml` | Key and riskiest scenario with all error branches (401/413/415/422/429/503) and rollback |
| Sequence — auth | `sequence-auth.puml` | Registration with consent, login, token restore and expiry |
| Class / domain | `class-backend.puml` | ORM entities, inference interface (Strategy: ONNX / mock), services |
| ER | `er-diagram.puml` | Tables, keys, cascade deletes |
| State | `state-diagnosis.puml` | Lifecycle of an analysis request / record |
| Activity / data flow | `activity-ml-pipeline.puml` | Dataset → split → baseline / fine-tune → evaluation → ONNX → backend |

Hardware/schematic diagrams are not applicable (no hardware part).

### Notes per diagram

- **Component.** The inference interface (`InferenceEngine`) separates the diagnosis service from the model. `OnnxEngine` is used in production; `MockEngine` only when `INFERENCE_BACKEND=mock` (tests, UI work) and its `model_version` starts with `mock`, so a mock result cannot be mistaken for a model result. Alternative considered: a separate inference micro-service; rejected for this stage because it adds a network hop and deployment unit without a scaling need (one model, < 20 MB).
- **Deployment.** Two containers (`api`, `db`) and two named volumes. TLS termination by a reverse proxy is required before any public deployment; the local demo uses HTTP on a LAN. Hosting location for personal data is still open (see Open decisions).
- **Sequence — analysis.** Validation happens in the cheapest-first order: JWT → rate limit → declared type → streamed size limit → decode. The file is written only after inference succeeds, and deleted again if the database commit fails, so no orphan files are left.
- **State.** Deletion is a hard delete of the row and the file (FR-11). The `deleted_at` column is kept for a possible future soft-delete/retention policy; it is not used now.
- **Class.** `Catalogue` keeps all user-facing wording outside the code, so translations can be reviewed in one file.

## Architecture decisions (ADR summary)

Full records with alternatives and trade-offs: [`docs/adr/`](adr/README.md). ADR-7 (referral rule) and ADR-8 (hosting in Kazakhstan, proposed) were added for PA2.

| # | Decision | Alternatives | Reason |
|---|----------|--------------|--------|
| ADR-1 | Modular monolith API (one FastAPI service) with in-process ONNX inference | Separate inference service | Simplicity; same Python preprocessing as training; one deployable |
| ADR-2 | Server-side inference first; on-device later (`docs/04` Decision 5) | On-device only; hybrid now | One inference path first; model can be updated without an app release |
| ADR-3 | Class taxonomy in a shared JSON file | Hard-coded in each module | Single source; startup check against model metadata |
| ADR-4 | Stateless JWT (HS256, 60 min), no refresh token | Server sessions; refresh tokens | Simple for one service; user signs in again after expiry. Refresh tokens: planned if usability review asks |
| ADR-5 | Hard delete on user request | Soft delete with retention | Data minimisation and user rights; no legal retention duty identified yet |
| ADR-6 | Uniform error body `{code, message}` | Framework defaults | The app maps `code` to RU/KK/EN messages |

## Trust boundaries and data handling

| Boundary / flow | Data | Control |
|-----------------|------|---------|
| Phone → API | e-mail, password, photo, JWT | HTTPS required outside the LAN demo (reverse proxy, planned); JWT in `Authorization` header only |
| Phone storage | JWT, language | `flutter_secure_storage` (Android Keystore / iOS Keychain); photos are not saved by the app |
| API → database | user, consent, results | Owner check on every record query; foreign IDs return 404 (no existence leak) |
| API → file storage | photo | Re-encoded JPEG without EXIF/GPS, random 128-bit name, outside the web root; served only through the owner-checked `GET /diagnoses/{id}/image` with `Cache-Control: private, no-store` |
| Model | photo pixels only | Runs in the API process; no external AI service is called |

**Retention:** results and photos are kept until the user deletes them or the account. Physical deletion is immediate; backup retention will be defined with the hosting choice.

## Backend security (implemented)

| Area | Measure | Evidence |
|------|---------|----------|
| Authentication | Argon2id password hashes [17]; JWT HS256 [18] with 60-minute expiry; same response and similar timing for unknown e-mail and wrong password | `security.py`, `test_auth.py` |
| Authorization | Owner-only access; 404 for foreign records | `services.get_owned`, `test_foreign_and_missing_records_return_404` |
| Transport | CORS allow-list from `CORS_ORIGINS`; security headers; HTTPS via reverse proxy (deployment) | `main.py`, `test_security_headers` |
| Image upload | MIME allow-list + real-format check by decoding; streamed 10 MB limit; decompression-bomb guard (40 MP); minimum 32×32; EXIF/GPS stripped; random names | `images.py`, `test_diagnoses.py` |
| Data minimisation | No legal name or medical history; `display_name` is any nickname | `schemas.RegisterRequest` |
| User rights | Delete one record + image; delete account + all records, consents, images | `test_delete_*` |
| Consent | Consent type, policy version (`2026-12-v1`), timestamp stored; revocation = account deletion (separate revocation endpoint TBC) | `test_register_stores_user_and_consent` |
| Secrets | Environment only; `.env` git-ignored; `.env.example` has placeholders | `config.py` |
| Abuse protection | Sliding-window limits on register/login (10/min/IP) and upload (20/min/IP) → 429 + `Retry-After` | `rate_limit.py`, `test_login_rate_limit` |
| Logging | Passwords, tokens and image bytes are never logged | code review |
| Container | Non-root user, health check | `backend/Dockerfile` |

## Quality attributes

| Attribute | Approach | Requirement | Status |
|-----------|----------|-------------|--------|
| Security | Controls above | NFR-02, NFR-06 | Implemented and tested |
| Privacy | Consent, metadata stripping, deletion, no third-party AI service | NFR-02 | Implemented; legal review TBC |
| Performance | In-process ONNX Runtime (~10–20 MB model), image resized to model input | NFR-01 | Server latency measured (`docs/12`) |
| Availability | `/health` + Docker health check + `restart` policy at deployment | NFR-03 | Probe implemented |
| Classification quality | Lesion-level split, baseline comparison, calibrated probabilities | NFR-04 | Measured on HAM10000 (`ml/reports/REPORT.md`) |
| Maintainability | Typed code, linters, tests, migrations, shared class config | NFR-07 | Implemented |

## Backend API contract

`docs/api/openapi.yaml` (v0.2.0, hand-maintained) and `docs/api/openapi.generated.json` (exported from the running code). Endpoint list and examples: `docs/api/README.md`.

## Open decisions

- Hosting location for personal data and TLS deployment (Law 94-V [12] applicability to skin photos: ask supervisor).
- Clinical review of class names, risk levels, recommendation wording and the 0.5 low-confidence threshold.
- On-device inference (target architecture, `docs/04` Decision 5).
- Rate limiting across several API replicas (needs a shared store such as Redis).
