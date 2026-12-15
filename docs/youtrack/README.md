# YouTrack: readiness-stage tasks

**Status:** imported on 15 December 2026 (22 issues, DIP-19…DIP-40). Board: Skin Disease AI Diploma Kanban Board (column field `Stage`). A `Due Date` field was added to the project.

Project: https://cuhakc.youtrack.cloud/projects/DIP (key `DIP`, Kanban board).

## Team in the tracker

| YouTrack login | Full name to show | Role |
|----------------|-------------------|------|
| `admin` | Sultan Agibaev | Backend, DevOps, project admin |
| `thefraze2007` | Arman Myrzakeldy Uly | AI / ML module |
| `240733` | Almukhammed | Mobile app, UX |

Set the full name in **Administration → Users → (user) → Full name**, or let the script below do it.

## Tasks

`DIP-tasks-readiness.csv` contains 22 tasks (DIP-14 … DIP-35): summary, description with *Result / Definition of done / Evidence / Owner*, assignee login, priority, due date and state. The `Issue Id` column is the ID used in branch names and commit messages (Git ID). The real YouTrack IDs are listed below.

### Option A — script (recommended)

1. In YouTrack: avatar → **Profile → Account Security → New token** (scopes: YouTrack, Hub). Copy it.
2. Run from the repository root:

```bash
export YOUTRACK_URL=https://cuhakc.youtrack.cloud
export YOUTRACK_TOKEN=perm:xxxx          # never commit the token
python docs/youtrack/import_to_youtrack.py --dry-run
python docs/youtrack/import_to_youtrack.py
```

The script sets the three full names, creates the issues in file order, sets Assignee, Priority, Due Date and State (mapped to the project's state names, e.g. Done/Fixed, Open/Submitted) and skips summaries that already exist. Revoke the token afterwards.

### Option B — manual

Create each row as an issue in DIP (Summary, Description, Assignee, Priority, Due date, State). Then on the Kanban board move "Done" tasks to the done column and attach the branch / commit links from the *Evidence* line.

## Mapping: Git task ID → YouTrack issue

The tasks were created in YouTrack on 15 December 2026. Because DIP-15…DIP-18 were already used for probation-period issues, YouTrack assigned the next free numbers. **YouTrack ID = Git ID + 5.** Branch names and commit messages use the Git ID; each YouTrack issue names its Git ID and links its branches and the release.

| Git ID (branches, commits, docs) | YouTrack issue | Task | Assignee | Stage |
|---|---|---|---|---|
| DIP-14 | [DIP-19](https://cuhakc.youtrack.cloud/issue/DIP-19) | Backend: FastAPI project, config, ORM models, Alembic migration | `admin` | Done |
| DIP-15 | [DIP-20](https://cuhakc.youtrack.cloud/issue/DIP-20) | Backend: registration with consent, login (Argon2id + JWT), profile, account deletion | `admin` | Done |
| DIP-16 | [DIP-21](https://cuhakc.youtrack.cloud/issue/DIP-21) | Backend: image validation, EXIF stripping, storage, inference adapter, diagnoses and classes endpoints | `admin` | Done |
| DIP-17 | [DIP-22](https://cuhakc.youtrack.cloud/issue/DIP-22) | Backend: security hardening and Docker Compose deployment | `admin` | Done |
| DIP-18 | [DIP-23](https://cuhakc.youtrack.cloud/issue/DIP-23) | Backend: automated tests on SQLite and PostgreSQL, coverage report | `admin` | Done |
| DIP-19 | [DIP-24](https://cuhakc.youtrack.cloud/issue/DIP-24) | Docs: technology decisions 2-3, architecture v1.0, new UML diagrams, OpenAPI v0.2.0 | `admin` | Done |
| DIP-20 | [DIP-25](https://cuhakc.youtrack.cloud/issue/DIP-25) | Measure server-side analysis latency (NFR-01) | `admin` | Done |
| DIP-21 | [DIP-26](https://cuhakc.youtrack.cloud/issue/DIP-26) | ML: HAM10000 preparation, class taxonomy, lesion-level split | `thefraze2007` | Done |
| DIP-22 | [DIP-27](https://cuhakc.youtrack.cloud/issue/DIP-27) | ML: frozen-feature baseline with full metrics | `thefraze2007` | Done |
| DIP-23 | [DIP-28](https://cuhakc.youtrack.cloud/issue/DIP-28) | ML: fine-tune MobileNetV3-Large, calibration, test evaluation | `thefraze2007` | Done |
| DIP-24 | [DIP-29](https://cuhakc.youtrack.cloud/issue/DIP-29) | ML: ONNX export, parity check, model card, backend integration | `thefraze2007` | Done |
| DIP-25 | [DIP-30](https://cuhakc.youtrack.cloud/issue/DIP-30) | ML: evaluate on smartphone/clinical photos and by skin tone (Fitzpatrick 17k / DDI) | `thefraze2007` | Backlog |
| DIP-26 | [DIP-31](https://cuhakc.youtrack.cloud/issue/DIP-31) | Mobile: Flutter project, API client, session, login/register with consent | `240733` | Done |
| DIP-27 | [DIP-32](https://cuhakc.youtrack.cloud/issue/DIP-32) | Mobile: capture/upload with photo-quality check, result screen | `240733` | Done |
| DIP-28 | [DIP-33](https://cuhakc.youtrack.cloud/issue/DIP-33) | Mobile: history with detail and delete, AI-limitations help, profile | `240733` | Done |
| DIP-29 | [DIP-34](https://cuhakc.youtrack.cloud/issue/DIP-34) | Mobile: RU/KK/EN localisation and tests | `240733` | Done |
| DIP-30 | [DIP-35](https://cuhakc.youtrack.cloud/issue/DIP-35) | Docs: mobile framework scoring, UX document update, screenshots | `240733` | Done |
| DIP-31 | [DIP-36](https://cuhakc.youtrack.cloud/issue/DIP-36) | Native-speaker review of KK/RU texts and usability test with 5 users | `240733` | Backlog |
| DIP-32 | [DIP-37](https://cuhakc.youtrack.cloud/issue/DIP-37) | Readiness report, README, AI-usage disclosure, release v0.2.0 | `admin` | Done |
| DIP-33 | [DIP-38](https://cuhakc.youtrack.cloud/issue/DIP-38) | Send readiness materials to supervisor and record feedback | `240733` | Backlog |
| DIP-34 | [DIP-39](https://cuhakc.youtrack.cloud/issue/DIP-39) | On-device inference prototype (ONNX/TFLite in Flutter) | `thefraze2007` | Backlog |
| DIP-35 | [DIP-40](https://cuhakc.youtrack.cloud/issue/DIP-40) | HTTPS deployment on a host and availability monitoring | `admin` | Backlog |
