# 04 — Technology comparison

**Status:** all five decisions scored. Decisions 1 and 5: Arman, 24 October 2026; Decisions 2–3: Sultan, December 2026; Decision 4: Almukhammed (comparison 24 October 2026, scoring December 2026). Choices are locked for implementation; supervisor review pending.

**Assessment use:** show alternatives, criteria, weighted scoring, and justification tied to requirement IDs (`docs/05-requirements-specification.md`).

## Instructions

1. Freeze requirement IDs before locking a choice.
2. Weights must sum to 1.0 per decision. Do not reverse-engineer scores to match a favourite.
3. Use a documented 1–5 scale (1 = least suitable, 5 = most suitable) unless the team agrees otherwise. Weighted total = sum of criterion weight multiplied by score.
4. Record the date and who scored. Disagreements go in notes.

**Proposed defaults (not chosen until tables are filled):** FastAPI, PostgreSQL, Flutter, PyTorch + TFLite/ONNX.

## Decision 1 — Model architecture

**Requirement IDs:** FR-03, FR-04, NFR-01, NFR-04.

**Scoring record:** draft scores by Arman, 24 October 2026, pending team review. Scale 1–5 (5 = most suitable). The criterion "accuracy on chosen dataset" is **not scored**: no baseline has been measured (TODO: measure, see `docs/08`). Add it, and re-score, after the first measured baseline.

| Criterion | Weight | Alt A: CNN, compact pretrained backbone (e.g. MobileNetV3 [4]) | Alt B: ViT / hybrid | Alt C: classical ML on handcrafted features |
|-----------|--------|------------------------------------------------------------|---------------------|-----------------------------------------------|
| Latency / model size on a phone (NFR-01) | 0.30 | 5 | 2 | 5 |
| Tooling: pretrained weights, mobile export | 0.20 | 5 | 3 | 3 |
| Literature support for skin classification | 0.30 | 5 | 3 | 2 |
| Explainability fit (FR-04, result screen) | 0.20 | 4 | 3 | 4 |
| **Weighted total** | 1.00 | **4.80** | **2.70** | **3.50** |
| Accuracy on chosen dataset | not scored | TODO: measure | TODO: measure | TODO: measure |

Rationale for scores:
- Latency / size: MobileNetV3 was designed and tuned for mobile CPUs [4]. Attention-based models add computational cost [13]. Handcrafted features are cheap to compute.
- Tooling: pretrained CNN weights and PyTorch to TFLite/ONNX export are mature (proposed defaults in the README); transformers are heavier to deploy; classical pipelines need hand-built feature code.
- Literature: CNNs are the dominant approach (over 70% of the papers in the survey [13]); see also [1], [10], [11]. Attention and transformers are covered but with the compute caveat [13]. Handcrafted-feature systems depend on feature quality and generalize poorly across datasets [13].
- Explainability: Grad-CAM was designed for CNNs [2], although its localization is coarse. Attention maps can be hard to interpret [13]. Classical features are interpretable but weak on multi-class tasks [13].

**Justification:** Alternative A has the highest draft total (4.80) and matches NFR-01 (response time, TODO target) and FR-04 (probabilities per class). The ranking is provisional: A must still reach acceptable recall on high-risk classes (NFR-04) in the measured baseline. Sensitivity check: if the latency weight is lowered to 0.10 and the literature weight raised to 0.50 (other weights unchanged), A stays first (4.80) and B and C tie (2.90 each), so only the winner is robust, not the order of B and C. TODO(Arman): recompute with the team's final weights.

## Decision 2 — Backend framework

**Requirement IDs:** FR-01, FR-02, FR-03, FR-05, FR-06, FR-07, NFR-01, NFR-02, NFR-03.

**Scoring record:** Sultan, December 2026 (readiness stage). Scale 1–5 (5 = most suitable). Scores are based on the official documentation of each framework and on the team's experience; no benchmark was run, so raw throughput is not a criterion.

| Criterion | Weight | Alt A: FastAPI | Alt B: Django + Django REST Framework | Alt C: Node.js (NestJS) |
|-----------|--------|----------------|----------------------------------------|-------------------------|
| OpenAPI contract generated from code (the API is contract-first, `docs/api/openapi.yaml`) | 0.25 | 5 | 3 | 4 |
| Same language as the ML module (Python: PIL, NumPy, ONNX Runtime in-process) | 0.30 | 5 | 5 | 2 |
| Multipart upload handling and request validation | 0.15 | 4 | 4 | 4 |
| Team familiarity (Python is used by all three members) | 0.20 | 4 | 3 | 2 |
| Built-in admin / ORM features we would actually use | 0.10 | 3 | 5 | 3 |
| **Weighted total** | 1.00 | **4.45** | **3.95** | **2.90** |

Rationale:
- FastAPI generates the OpenAPI document from type annotations, which keeps the implementation and `docs/api/openapi.yaml` aligned (checked by a test, `backend/tests/test_misc.py`). DRF needs an extra schema generator (e.g. drf-spectacular). NestJS has a Swagger module but needs decorators on every DTO.
- Inference runs in the same Python process (ONNX Runtime), so image preprocessing is shared code with the ML module. A Node.js backend would need a separate Python inference service.
- Django's admin and ORM are strong, but the project has four tables and no admin workflow; this criterion has a low weight.

**Justification:** Alternative A (FastAPI) has the highest total (4.45). Sensitivity check: with equal weights (0.20 each) FastAPI still leads (4.20 vs 4.00 vs 3.00). **Locked: FastAPI.**

## Decision 3 — Database

**Requirement IDs:** FR-01, FR-05, FR-11, NFR-02, NFR-03.

**Scoring record:** Sultan, December 2026. Scale 1–5.

| Criterion | Weight | Alt A: PostgreSQL | Alt B: SQLite | Alt C: MongoDB |
|-----------|--------|-------------------|---------------|----------------|
| Relational integrity: foreign keys and `ON DELETE CASCADE` for account deletion (FR-11) | 0.35 | 5 | 4 | 2 |
| Concurrent writes from several API workers | 0.20 | 5 | 2 | 5 |
| JSON storage for the probability map (FR-04) | 0.15 | 5 (JSONB) | 3 (JSON text) | 5 |
| Hosting / operations (Docker image, managed offers, backups) | 0.15 | 4 | 5 | 4 |
| Migration tooling with SQLAlchemy/Alembic | 0.15 | 5 | 4 | 1 |
| **Weighted total** | 1.00 | **4.85** | **3.60** | **3.20** |

**Justification:** PostgreSQL has the highest total (4.85). SQLite is kept for automated tests and a zero-setup local demo; the same test suite also runs against PostgreSQL 16 (`TEST_DATABASE_URL`, see `docs/08`). **Locked: PostgreSQL 16.**

## Decision 4 — Mobile framework

**Requirement IDs:** FR-02, FR-08.

**Decision:** which framework to use for the Android/iOS client that captures a photo, sends it to the backend and shows the result. First comparison by Almukhammed (24 October 2026, commit `7216736`); scored in December 2026.

| Criterion | Flutter | React Native | Kotlin (native Android) |
|---|---|---|---|
| Cross-platform (Android + iOS) | Yes, one codebase | Yes, one codebase | Android only |
| Camera and gallery | Official plugin `image_picker` | Community and Expo libraries | Native APIs |
| REST API integration | `http` package | fetch / axios | Retrofit and similar |
| Development speed for a small team | High | High | Lower: a second app is needed for iOS |
| On-device inference later | TFLite/ONNX plugins exist (not yet evaluated) | ONNX Runtime React Native exists (not yet evaluated) | Native TFLite support |

**Scoring** (scale 1–5):

| Criterion | Weight | Flutter | React Native | Kotlin |
|-----------|--------|---------|--------------|--------|
| One codebase for Android and iOS | 0.30 | 5 | 5 | 1 |
| Camera / gallery support | 0.20 | 5 | 4 | 5 |
| Development speed and UI toolkit (Material 3, RU/KK/EN text) | 0.25 | 5 | 4 | 3 |
| Team experience | 0.15 | 3 | 3 | 2 |
| Path to on-device inference (Decision 5) | 0.10 | 4 | 4 | 5 |
| **Weighted total** | 1.00 | **4.60** | **4.15** | **2.85** |

**Conclusion:** Flutter (4.60), as implemented in `mobile/`. Reason: a single codebase for both platforms with official camera/gallery support. **Limitations:** the comparison is based on official documentation; no benchmarks were run. **Locked: Flutter.**

## Decision 5 — Model deployment (server vs on-device)

**Requirement IDs:** FR-02, FR-03, FR-04, NFR-01, NFR-02, NFR-03, NFR-04.

**Scoring record:** draft scores by Arman, 24 October 2026, pending review by Sultan (backend owner). Scale 1–5. Weights come from the survey (`docs/01`), not from preference: 11 of 20 respondents accepted only on-device processing, 8 of 20 accepted a protected server with clear terms, and photo privacy was rated 4–5 by 12 of 20 (F5). Offline operation had a mean of 2.45/5, so it gets a low weight.

| Criterion | Weight | Alt A: server-side inference | Alt B: on-device (TFLite/ONNX) | Alt C: hybrid (on-device by default, optional server with consent) |
|-----------|--------|------------------------------|--------------------------------|--------------------------------------------------------------------|
| Privacy of images (NFR-02) | 0.40 | 2 | 5 | 4 |
| Offline | 0.10 | 1 | 5 | 4 |
| Update model without store release | 0.20 | 5 | 2 | 4 |
| Device performance (NFR-01) | 0.30 | 5 | 2 | 3 |
| **Weighted total** | 1.00 | **3.40** | **3.50** | **3.70** |

Rationale for scores:
- Privacy: server inference sends every photo off the device; on-device keeps it; hybrid keeps it by default and sends only with consent.
- Offline: only on-device paths work without a connection.
- Updates: a server model changes instantly; an on-device model needs an app update or a model download.
- Device performance: a server removes the phone limit; on-device latency depends on the phone (TODO: measure on at least one mid-range phone).

**Justification:** Alternative C has the highest draft total (3.70), narrowly ahead of B (3.50) and A (3.40). The margin is small, so the choice rests on the survey privacy split and on measurements that do not exist yet: quality after compression, latency and model size on a phone (all TODO: measure). Implementation effort is not scored: a hybrid needs two inference paths, which Sultan should weigh in (TODO(Sultan)). Export formats TFLite/ONNX remain **proposed, pending this comparison**.

**Implementation decision for the readiness stage (December 2026, Sultan and Arman):** the first working version uses **server-side inference** (ONNX Runtime inside the backend). Reasons: (1) one inference path is needed before a second one; (2) the model can be replaced without an app release while it is still being improved; (3) the same ONNX file is the starting point for on-device inference. This is a deliberate step towards Alternative C, not a reversal of the survey finding: photos are sent only after explicit consent (FR-01), are stored without EXIF/GPS metadata, and can be deleted by the user (FR-11). On-device inference remains planned for the final stage (YouTrack task "On-device inference prototype"). Measured server latency is in `ml/reports/export_report.json`.

## Summary of locked choices

| Decision | Choice | Date locked | Approved by |
|----------|--------|-------------|-------------|
| Model architecture | MobileNetV3-Large, ImageNet-pretrained, fine-tuned (Alt A); measured against the frozen-feature baseline in `ml/reports/` | December 2026 | Team; supervisor review pending |
| Backend framework | FastAPI | December 2026 | Team; supervisor review pending |
| Database | PostgreSQL 16 (SQLite for tests/local demo) | December 2026 | Team; supervisor review pending |
| Mobile framework | Flutter | December 2026 | Team; supervisor review pending |
| Deployment | Server-side ONNX inference now; hybrid (on-device by default) remains the target, see Decision 5 | December 2026 | Team; supervisor review pending |
