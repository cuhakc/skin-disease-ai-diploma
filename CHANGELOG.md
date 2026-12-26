# Changelog

## mtr — unreleased

- CI for backend (SQLite, PostgreSQL), ML and mobile tests.
- Demo start for macOS, automatic check of the core scenario, progress metrics (PV, EV, AC, burndown).
- Updated risk register and demo script (`docs/mtr/`).

## pa2 — December 2026

- Requirements v1.1 (FR-16, FR-17, NFR-08, NFR-09), backlog, effort estimate, sprint plan, risk register, standards check, evaluation protocol (`docs/pa2/`); ADR records (`docs/adr/`).
- Seven tests of the real ONNX model; use-case diagram updated to the implemented system.

## v0.2.0-readiness — December 2026 (readiness pre-defence)

### Added
- Backend: FastAPI implementation of all endpoints of the API contract; PostgreSQL schema with Alembic migration; Argon2id + JWT authentication with stored consent; JPEG/PNG validation with real-format check and EXIF/GPS stripping; owner-only access; record and account deletion; RU/KK/EN wording via `Accept-Language`; rate limiting; security headers; Docker image and Docker Compose; 37 automated tests (SQLite and PostgreSQL). (DIP-14…DIP-20, Sultan)
- ML: HAM10000 preparation with de-duplication; 7-class taxonomy in `config/classes.json`; lesion-level stratified split (committed); frozen-feature baseline; fine-tuned MobileNetV3-Large with temperature scaling; full evaluation with bootstrap confidence intervals; ONNX export with parity check; model card; unit tests. (DIP-21…DIP-24, Arman)
- High-risk referral rule (FR-15): threshold 0.35 on the sum of high-risk probabilities, chosen on validation data; implemented in the backend.
- Mobile: Flutter app with sign-in/registration with consent, camera/gallery capture with photo-quality warnings, result screen, history with deletion, AI-limitations help, profile with language switch and account deletion; RU/KK/EN; 16 tests. (DIP-26…DIP-30, Almukhammed)
- Diagrams: deployment, two sequence diagrams, backend class diagram, state diagram, ML pipeline activity diagram; component and context diagrams updated; all exported to PNG/SVG.
- Docs: requirements v1.0, architecture v1.0, technology decisions 2–4 scored and locked, test report, YouTrack task list and import script, deployment guide, API description, third-party licences, AI-usage disclosure, readiness report.

### Changed
- OpenAPI contract v0.1.0 → v0.2.0 (`low_confidence`, `GET /diagnoses/{id}/image`, 429 responses, localised wording, fixed 10 MB limit).
- Literature: references [15]–[19] added.

## prob-period-1 — 24 October 2026 (probation period)
- Documentation-first stage: proposal, evidence of relevance (survey n=20), literature review, existing systems, draft requirements, draft diagrams, UX description, verification plan, YouTrack tasks DIP-1…DIP-13.
