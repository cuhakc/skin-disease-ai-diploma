# 11 — Use of generative AI tools

Required by section 3.2 of the AITU guidelines (transparency of AI use).

| Item | Value |
|------|-------|
| Tool | Claude (Anthropic), model Claude Opus 5.5, used through the Claude app with a code workspace |
| Date of use | 15 December 2026 |
| Stage | Readiness stage (December–January): implementation of backend, ML pipeline and mobile app; updating documentation, diagrams and YouTrack task list |
| Who used it | The team (session started by Sultan Agibaev on behalf of the team) |

## What the tool was used for

| Area | AI contribution | Commits / files |
|------|-----------------|-----------------|
| Backend (`backend/`) | Generated the FastAPI code, Alembic migration, Dockerfile and tests from the team's existing API contract (`docs/api/openapi.yaml` v0.1), ER diagram and security table (`docs/06`, written by Sultan in October 2026) | DIP-14 … DIP-20 |
| ML (`ml/`) | Generated data-preparation, split, baseline, training, metrics and export scripts from Arman's evaluation plan (`docs/08`) and notebook skeleton; **ran** the experiments on CPU. All numbers in `ml/reports/` are outputs of these runs, not written by hand | DIP-21 … DIP-24 |
| Mobile (`mobile/`) | Generated the Flutter screens, API client, RU/KK/EN strings and widget tests from Almukhammed's screen descriptions (`docs/07`) and framework comparison | DIP-26 … DIP-30 |
| Documents | Drafted updates of docs/02, 04–09, 12, READMEs, diagrams (PlantUML), YouTrack task list | DIP-19, DIP-30, DIP-32 |

## What was **not** delegated / how outputs were checked

- Requirements, scope, datasets, survey, literature [1]–[14] and the first versions of all design documents were produced by the team in September–October 2026 (tag `prob-period-1`).
- AI-generated code is checked by automated tests (backend 37 tests on SQLite and PostgreSQL, Flutter 16 tests, ML unit tests), linters (`ruff`, `flutter analyze`) and by running the system end to end.
- New references [15]–[19] were checked against Crossref, PMLR, arXiv and the RFC Editor; no reference was taken from the AI without that check.
- No personal data of respondents or users was given to the tool. The dataset used is public (HAM10000).
- Kazakh and Russian UI texts produced with AI help still need native-speaker review (DIP-31).
- Each owner must read, understand and be able to explain every file in their module before the pre-defence (guidelines, section 3.2: "the author must understand and be able to explain any included fragment").

## Responsibility

The team members remain responsible for the content, correctness and justification of all materials. This file must be updated whenever AI tools are used again.

## PA2, 22 December 2026

| Item | Value |
|------|-------|
| Tool | Claude (Anthropic), model Claude Opus 5.6, Claude app with a code workspace |
| Used for | Compiling the PA2 report; drafting FR-16, FR-17, NFR-08, NFR-09, ADR texts, effort estimates, risk probabilities and costs; usability test plan and the PA2 part of `docs/07`; reading sources on standards, law and prices; `backend/tests/test_onnx_engine.py`; use-case diagram; running tests and latency |
| To be checked by the team | Every estimate, probability, cost and new requirement; each owner confirms own items before submission |

Key prompts: `docs/ai-log.md`.

## MTR, 23–26 December 2026

| Item | Value |
|------|-------|
| Tool | Claude (Anthropic), model Claude Opus 5.6, Claude app with a code workspace |
| Used for | Drafting the progress report; `scripts/demo_check.py`, `scripts/run_demo_mac.command`, `scripts/progress_metrics.py`, `.github/workflows/ci.yml`; running tests; proposing risk changes; practice questions for the oral review |
| Not used for | Answers during the review |
