# 09 — Project management and risks

**Status (December 2026):** updated for the readiness stage. YouTrack project: https://cuhakc.youtrack.cloud/projects/DIP (Kanban). Readiness-stage tasks are listed below with their Git IDs DIP-14…DIP-35 (used in branches and commits); in YouTrack they are **DIP-19…DIP-40** (YouTrack ID = Git ID + 5, full mapping in `docs/youtrack/README.md`).

**PA2 (22 December 2026):** the current backlog, effort estimate, sprint plan and risk register are in `docs/pa2/`. They replace the risk table and the open dates below; moving DIP-34 (YouTrack DIP-39) from 15 February to 7 March 2027 is proposed and has to be confirmed by Arman. New tasks have YouTrack numbers DIP-41…DIP-53.

**Assessment use:** Git and YouTrack workflow, responsibilities, milestones, risks, dependencies, and supervision evidence.

## Tools

| Tool | Purpose | Link / status |
|------|---------|---------------|
| Git | Source control and review | This repository |
| YouTrack | Project key DIP; Kanban board | https://cuhakc.youtrack.cloud/projects/DIP |
| Pull requests | Review | .github/pull_request_template.md |

## Branching and commits

Use task-based feature branches in the form DIP-<number>-<short-slug>, merged into the default branch with a merge commit; commit messages start with the task ID. Each student commits under their own Git identity:

| Team member | Role | YouTrack login | Git author e-mail |
|-------------|------|----------------|-------------------|
| Sultan Agibaev | Backend, DevOps, YouTrack hygiene | `admin` | agibaevboysultan@gmail.com (GitHub `cuhakc`) |
| Arman Myrzakeldy Uly | AI / ML module | `thefraze2007` | thefraze2007@gmail.com (GitHub `arman381`) |
| Almukhammed | Mobile app, UX | `240733` | amantaialmukhammed@gmail.com (GitHub `almukhammed77`) |

AI assistance used for code and documents in the readiness stage is disclosed in `docs/11-ai-usage.md`.

## Responsibility matrix (draft)

| Area | Arman | Sultan | Almukhammed | Supervisor |
|------|-------|--------|---------|------------|
| Literature / ML quality | R | C | I | A |
| Backend / security | C | R | I | A |
| Mobile / UX | I | C | R | A |
| Shared documentation | R | R | R | A |
| YouTrack hygiene | C | R | C | I |

R = responsible, A = accountable for academic oversight, C = consulted, I = informed. Confirm the matrix with the team and supervisor.

## Milestones

| Milestone | Target date | Evidence |
|-----------|-------------|----------|
| First pre-defence (probation period) | 24 October 2026 — done | Tag `prob-period-1` |
| Readiness pre-defence (Dec–Jan) | December 2026 | Tag `v0.2.0-readiness`, `docs/12-readiness-report.md` |
| Phone-photo and skin-tone evaluation | 20 January 2027 | DIP-25 |
| Usability test and translation review | 15 January 2027 | DIP-31 |
| HTTPS deployment | 31 January 2027 | DIP-35 |
| On-device inference prototype | 15 February 2027 | DIP-34 |
| Requirements review | TODO(team) | Draft requirements reviewed |
| Architecture review | TODO(team) | Architecture description and editable diagrams reviewed |
| Literature and comparison review | TODO(team) | Verified sources and completed comparison tables |
| Model baseline | 15 December 2026 — done | `ml/reports/` |
| API implementation | 15 December 2026 — done | `backend/`, tests |
| Mobile app (5 screens) | 15 December 2026 — done | `mobile/`, screenshots |
| Final defence | TODO(team) | Approved deliverables |

## Risk register

Ratings: draft team assessment, December 2026 (L = low, M = medium, H = high).

| Risk | Probability | Impact | Mitigation | Owner |
|------|-------------|--------|------------|-------|
| Dataset shortage or representation bias | H | H | Compare candidate datasets, inspect representation, check licences, and report limitations | Arman |
| Model accuracy is inadequate for intended decision support | M | H | Establish a baseline, use a leakage-aware evaluation plan, confirm thresholds, and avoid clinical claims | Arman |
| Ethics, privacy, or legal requirements for skin photos are unresolved | M | H | Confirm approvals and data handling with Akerke Akanova before collection or processing | Sultan / team |
| Integration problems between model, API, and mobile client | L (mitigated: integrated and tested) | M | Agree API contract and integration checkpoints; use a mock inference interface first | Sultan / Almukhammed |
| Schedule slips before assessment milestones | M | M | Keep dates visible in Kanban, review dependencies regularly, and prioritize assessed deliverables | Team |

| Domain shift: model trained on dermatoscopic images, users send phone photos | H | H | Low-confidence flag, explicit limitation on the Help screen, DIP-25 phone/clinical evaluation, consider Fitzpatrick 17k training data | Arman |
| Over-trust of the result by users | M | H | Disclaimer on every result, recommendation always present, "how to read probabilities" text, usability test (DIP-31) | Almukhammed |
| Contribution of each member not visible | L | H | Task branches per owner, commits under own identity, YouTrack assignees, `docs/11` AI disclosure | Sultan |

## Dependencies

| Work | Dependency | Owner / status |
|------|------------|----------------|
| Survey summary | Actual Google Form export, consent/notice review, and documented calculation method | Team; TODO |
| Relevance chapter | Survey summary and verified external sources | Arman; TODO |
| Model training | Class taxonomy, dataset access/licence review, and split protocol | Arman; TODO |
| Diagnosis API | Agreed requirements and inference interface | Sultan; mock interface planned |
| Mobile upload and result | Reviewed UX, API contract, and supported languages | Almukhammed / Sultan; done in DIP-26…DIP-29 |
| Technology decision | Requirements, criteria, and evidence for alternatives | Team; TODO |
| Supervisor sign-off | Review time with Akerke Akanova | Team; TODO |

## Readiness-stage tasks (December 2026 – February 2027)

IDs in this table are Git IDs; YouTrack issue = Git ID + 5 (e.g. DIP-14 → [DIP-19](https://cuhakc.youtrack.cloud/issue/DIP-19)).

Each task has result, description, assignee, priority, due date, definition of done, evidence and status, as required by section 2.5.2 of the guidelines. Full text: `docs/youtrack/DIP-tasks-readiness.csv`. Import: `docs/youtrack/README.md`.

| ID | Task | Assignee (login) | Priority | Due | Status | Definition of done |
|----|------|------------------|----------|-----|--------|--------------------|
| DIP-14 | Backend: FastAPI project, config, ORM models, Alembic migration | Sultan (`admin`) | Critical | 2026-12-15 | Done | `alembic upgrade head` succeeds on PostgreSQL 16; `alembic check` reports no drift; app starts. |
| DIP-15 | Backend: registration with consent, login (Argon2id + JWT), profile, account deletion | Sultan (`admin`) | Critical | 2026-12-15 | Done | 422 without consent, 409 duplicate, 401 wrong password/expired token, 204 on delete; tests green. |
| DIP-16 | Backend: image validation, EXIF stripping, storage, inference adapter, diagnoses and classes endpoints | Sultan (`admin`) | Critical | 2026-12-15 | Done | 413/415/422/503 paths tested; EXIF removed; foreign record 404; probabilities sum to 1. |
| DIP-17 | Backend: security hardening and Docker Compose deployment | Sultan (`admin`) | Major | 2026-12-15 | Done | 429 with Retry-After tested; `docker compose up --build` documented step by step. |
| DIP-18 | Backend: automated tests on SQLite and PostgreSQL, coverage report | Sultan (`admin`) | Major | 2026-12-15 | Done | All tests pass on both databases; statement coverage >= 80%; ruff clean. |
| DIP-19 | Docs: technology decisions 2-3, architecture v1.0, new UML diagrams, OpenAPI v0.2.0 | Sultan (`admin`) | Major | 2026-12-15 | Done | Weights sum to 1.0; PNG/SVG exported; OpenAPI validates. |
| DIP-20 | Measure server-side analysis latency (NFR-01) | Sultan (`admin`) | Normal | 2026-12-15 | Done | Result recorded in docs/12 with model version, host, image sizes. |
| DIP-21 | ML: HAM10000 preparation, class taxonomy, lesion-level split | Arman (`thefraze2007`) | Critical | 2026-12-15 | Done | No lesion in two subsets (asserted); split CSVs committed; counts documented. |
| DIP-22 | ML: frozen-feature baseline with full metrics | Arman (`thefraze2007`) | Major | 2026-12-15 | Done | C chosen on validation; test used once; report JSON with commit, seed, split. |
| DIP-23 | ML: fine-tune MobileNetV3-Large, calibration, test evaluation | Arman (`thefraze2007`) | Critical | 2026-12-15 | Done | Report with per-class P/R/F1/specificity/AUROC, confusion matrix, ECE, high-risk recall + 95% CI; comparison with baseline. |
| DIP-24 | ML: ONNX export, parity check, model card, backend integration | Arman (`thefraze2007`) | Critical | 2026-12-15 | Done | Max probability difference ONNX vs PyTorch < 1e-3 on test images; latency recorded; backend starts with the model. |
| DIP-25 | ML: evaluate on smartphone/clinical photos and by skin tone (Fitzpatrick 17k / DDI) | Arman (`thefraze2007`) | Major | 2027-01-20 | Open | Metrics reported separately from HAM10000; limitations stated; no claims beyond the sample. |
| DIP-26 | Mobile: Flutter project, API client, session, login/register with consent | Almukhammed (`240733`) | Critical | 2026-12-15 | Done | Create-account disabled until consent; server errors shown in RU/KK/EN; widget tests green. |
| DIP-27 | Mobile: capture/upload with photo-quality check, result screen | Almukhammed (`240733`) | Critical | 2026-12-15 | Done | Upload works against the backend; > 10 MB blocked; dark/blurry warning; widget tests green. |
| DIP-28 | Mobile: history with detail and delete, AI-limitations help, profile | Almukhammed (`240733`) | Major | 2026-12-15 | Done | Delete with confirmation removes the record; account deletion signs out; widget tests green. |
| DIP-29 | Mobile: RU/KK/EN localisation and tests | Almukhammed (`240733`) | Major | 2026-12-15 | Done | Key-parity test passes; language switch tested; flutter analyze clean. |
| DIP-30 | Docs: mobile framework scoring, UX document update, screenshots | Almukhammed (`240733`) | Normal | 2026-12-15 | Done | Weights sum to 1.0; screenshots from the running app in RU/KK/EN. |
| DIP-31 | Native-speaker review of KK/RU texts and usability test with 5 users | Almukhammed (`240733`) | Major | 2027-01-15 | Open | Review log filled in docs/07; results reported honestly with n and limitations. |
| DIP-32 | Readiness report, README, AI-usage disclosure, release v0.2.0 | Sultan (`admin`) | Critical | 2026-12-15 | Done | Every readiness item links to evidence; tag pushed. |
| DIP-33 | Send readiness materials to supervisor and record feedback | Almukhammed (`240733`) | Critical | 2026-12-20 | Open | Date, channel and reply recorded; actions created as YouTrack tasks. |
| DIP-34 | On-device inference prototype (ONNX/TFLite in Flutter) | Arman (`thefraze2007`) | Normal | 2027-02-15 | Open | Model runs on at least one mid-range Android phone; size, latency and recall before/after compression reported. |
| DIP-35 | HTTPS deployment on a host and availability monitoring | Sultan (`admin`) | Major | 2027-01-31 | Open | Hosting choice checked against Law 94-V with supervisor; availability measured over 14 days. |

Workload: Sultan 9 tasks (backend, deployment, readiness report), Arman 6 (ML), Almukhammed 7 (mobile, UX, supervisor communication).

## Draft task proposals from October 2026 (historical, superseded)

These were proposals numbered P-1…P-25 before the tracker was filled; the issues actually used in the probation period are DIP-1…DIP-13 (see branch names), and readiness-stage issues are DIP-14…DIP-35 above.

The rows below are draft task proposals for the DIP Kanban board, not existing YouTrack issues. Confirm owners, deadlines, and the priority mapping before creating them. DIP-1 owner is Sultan as specified.

| ID | Title | Owner | Expected outcome | Acceptance criteria | Deadline | Priority (draft) |
|----|-------|-------|------------------|---------------------|----------|------------------|
| P-1 | Repository baseline and DIP Kanban tracking setup | Sultan | Repository and task-tracking baseline | Repository documentation identifies the DIP Kanban board; project URL is recorded when available; branch and review workflow is documented | TODO | High |
| P-2 | Complete project proposal and scope | Team | Reviewed proposal draft | Goal, scope, users, constraints, and expected outcomes are documented; unsupported claims are marked TODO | TODO | High |
| P-3 | Record Google Form survey instrument and collection status | Almukhammed | Survey evidence metadata | Form link, version, collection status, population/sampling approach, consent status, and export location are recorded when known | TODO | High |
| P-4 | Summarize Google Form responses from the real export | Arman | Evidence summary based on actual responses | Every count and percentage is traceable to the export and calculation method; no invented responses; limitations are stated | TODO | High |
| P-5 | Gather verified external evidence of relevance | Arman | Source-backed relevance section | Each claim has a verified source, IEEE citation, locator, and access date where applicable | TODO | High |
| P-6 | Review literature on classification methods and datasets | Arman | Verified analysis-table entries | Sources are real, citations follow IEEE style, reported datasets/metrics match sources, and licensing questions are recorded | TODO | High |
| P-7 | Review literature on bias, explainability, mobile inference, and data protection | Arman | Verified analysis-table entries and synthesis | Relevant sources are verified; limitations and project relevance are separated from source claims | TODO | Normal |
| P-8 | Compare existing dermatology-related systems | Almukhammed | Source-linked system comparison | Three to five systems are identified; each filled feature cell has a source; unknowns are not guessed | TODO | High |
| P-9 | Compare candidate model architectures | Arman | Weighted model-architecture decision | Alternatives, criteria, weights totaling 1.0, evidence-based scores, requirement links, and rationale are recorded | TODO | High |
| P-10 | Compare backend framework and database alternatives | Sultan | Weighted backend/database decisions | Alternatives, criteria, weights totaling 1.0, evidence-based scores, requirement links, and rationale are recorded | TODO | High |
| P-11 | Compare mobile framework alternatives | Almukhammed | Weighted mobile-framework decision | Alternatives, criteria, weights totaling 1.0, evidence-based scores, requirement links, and rationale are recorded | TODO | Normal |
| P-12 | Compare server-side, on-device, and hybrid inference | Sultan | Deployment decision with ML input | Privacy, offline capability, latency, updates, and device constraints are scored with evidence and linked requirements | TODO | High |
| P-13 | Draft and review functional requirements | Team | FR table with owners and verification | Authentication, upload, analysis, result, history, referral, disclaimer, and RU/KK/EN support have IDs and measurable acceptance criteria | TODO | High |
| P-14 | Draft and review non-functional requirements | Sultan | NFR table with open thresholds explicit | Response time, data protection, availability, classification quality, and disclaimer consistency are specified; unapproved thresholds remain TODO | TODO | High |
| P-15 | Create UX prototype in RU, KK, and EN | Almukhammed | Linked prototype and screen flow | Login, photo capture/upload, result, history, and recommendation screens are present; disclaimer is visible; translations are reviewed | TODO | High |
| P-16 | Create editable architecture diagrams | Sultan | PlantUML source and exports | System context, use case, and draft component diagrams are editable and exportable to PNG/SVG; open decisions are marked | TODO | High |
| P-17 | Define ML verification and baseline protocol | Arman | Model evaluation protocol | Metrics, patient-level split, baseline, real-phone-photo conditions, and limitations are specified without fabricated results | TODO | High |
| P-18 | Define API, security, UI, and integration checks | Sultan | Requirement-linked verification plan | Authentication, upload validation, per-user access, history, result fields, disclaimer, language, and error cases map to verification methods | TODO | High |
| P-19 | Confirm survey and image data ethics/privacy process | Sultan | Documented data-handling questions and approvals | Consent, image storage, access, retention, and supervisor/ethics questions are documented before collecting or processing images | TODO | High |
| P-20 | Review project risks and dependencies with the team | Sultan | Updated risk register and dependency list | Probability, impact, mitigation, owner, and dependencies are reviewed and dated; unresolved values remain marked TODO | TODO | Normal |
| P-21 | Record supervisor feedback and actions | Team | Accurate supervisor feedback log | Actual feedback from Akerke Akanova is recorded or linked; each action has owner and status; no feedback is fabricated | TODO | High |
| P-22 | Evaluate dataset candidates and licences | Arman | Dataset selection note | Candidate datasets are labelled as candidates until reviewed; licence, suitability, and representation evidence are recorded | TODO | High |
| P-23 | Implement backend API skeleton after design review | Sultan | Backend implementation and API specification | Approved auth, upload, diagnosis, history, access-control, health, and disclaimer requirements are implemented and documented | TODO | Normal |
| P-24 | Implement mobile client and API integration after prototype review | Almukhammed | Mobile implementation | Approved screens support RU/KK/EN and integrate photo upload, result, disclaimer, recommendation, and history flows | TODO | Normal |
| P-25 | Assemble and review final diploma deliverables | Team | Final report and assessment package | Required documents, diagrams, prototype, verification evidence, project tracking, and supervisor feedback are linked and reviewed | TODO | High |

## Supervision and progress evidence

Supervisor: Akerke Akanova. Academic title, contact, meeting cadence, and feedback status: TODO(team). Record feedback only after it is received in [10-supervisor-feedback.md](10-supervisor-feedback.md).
