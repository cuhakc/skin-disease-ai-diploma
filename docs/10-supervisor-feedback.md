# 10 — Supervisor feedback

**Status:** log template. Do not invent meetings, quotes, or signatures.

**Assessment use:** evidence that the work is supervised through comments, required changes, and team responses.

## Supervisor

| Field | Value |
|-------|--------|
| Full name | Akerke Akanova |
| Academic title | TODO(team) |
| Department / university | AITU, Software Engineering; confirm official wording |
| Contact | TODO(team) |
| Meeting / feedback process | TODO(team) |

## Feedback log

Copy comments verbatim or attach a screenshot/PDF. Paraphrase only if labelled as paraphrase. No feedback has been entered yet.

| Date | Format (meeting / email / written) | Supervisor comment (verbatim or attachment) | Required changes | Team response | Evidence (file / YouTrack) | Closed? |
|------|-------------------------------------|---------------------------------------------|------------------|---------------|----------------------------|---------|
| | | | | | | |

## Pre-defence checklist

Tick only when artefacts exist and have actually been reviewed.

| Item | Location | Supervisor seen? | Notes |
|------|----------|------------------|-------|
| Proposal | 00-project-proposal.md | TODO | |
| Evidence of relevance | 01-evidence-of-relevance.md | TODO | Google Form summary pending actual export/review |
| Literature review | 02-literature-review.md | TODO | IEEE style |
| Existing-system comparison | 03-existing-systems-comparison.md | TODO | |
| Technology comparison | 04-technology-comparison.md | TODO | |
| Requirements | 05-requirements-specification.md | TODO | Draft |
| Architecture diagrams | 06-architecture.md, diagrams/ | TODO | Editable PlantUML sources |
| UX prototype | 07-ux-prototype.md | TODO | |
| Verification plan | 08-verification-evaluation-plan.md | TODO | |
| Git + YouTrack | Repository + DIP Kanban URL TODO | TODO | |
| Supervisor feedback | This file | TODO | |

## Actions after feedback

| Action | Owner | Due | Status |
|--------|-------|-----|--------|
| | | | |


## Letter to the supervisor

**Date sent:** TODO(Amantay): date and channel (email/messenger)

**To:** Akerke Akanova

**Content:**
Repository: https://github.com/cuhakc/skin-disease-ai-diploma
Materials: project proposal (docs/00), requirements (docs/05), existing systems (docs/03), UX prototype (docs/07).

Questions:
1. Is the survey (n=20) accepted as evidence of relevance instead of 3–5 interviews?
2. Do you agree with the scope and the number of classes?
3. Please share any comments on the submitted materials.

## Supervisor reply

TODO: no reply yet. Record the date and the reply text or summary when received. Do not fill in before a real reply.

## Letter for the readiness stage (draft, to send — YouTrack DIP-33)

**To:** Akerke Akanova
**Status:** prepared on 15 December 2026, not yet sent. Record the date and channel when sent.

Subject: Skin Disease AI diploma — materials for the readiness pre-defence

Dear Akerke Akanova,

the intermediate version of our project is in the repository https://github.com/cuhakc/skin-disease-ai-diploma (tag `v0.2.0-readiness`). Summary: `docs/12-readiness-report.md`.

1. Working system: FastAPI backend with PostgreSQL, Flutter app (RU/KK/EN), and a MobileNetV3 model trained on HAM10000 and served through ONNX Runtime.
2. Requirements v1.0 (`docs/05`), architecture with 10 diagrams (`docs/06`), test report with 30 test cases (`docs/08`), model evaluation (`ml/reports/REPORT.md`).
3. Use of AI tools is disclosed in `docs/11-ai-usage.md`.

Questions:
1. Do you approve the 7-class HAM10000 taxonomy and the high-risk group (melanoma, basal cell carcinoma, actinic keratosis / Bowen's disease)?
2. What recall for the high-risk group would you consider acceptable for decision support, and should the "see a specialist" rule use the sum of high-risk probabilities (threshold table in `ml/reports/REPORT.md`)?
3. Is server-side processing acceptable for this stage, given consent and deletion, with on-device inference as the next step?
4. Can you advise whether Law 94-V applies to skin photographs without other identifiers, and which hosting would be acceptable?

Best regards,
Sultan Agibaev, Arman Myrzakeldy Uly, Almukhammed
