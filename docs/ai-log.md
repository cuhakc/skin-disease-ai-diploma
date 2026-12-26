# AI log (key prompts)

| Date | Tool | Prompt | Output | Checked by |
|------|------|---------------------|--------|------------|
| 2026-12-22 | Claude Opus 5.6 | "смотри вот это у нас первый ассик, надо сделать продолжение второй ассик по критериям четко все сделать я дам доступ сделай" (attached: PA1 report, PA2 assignment) | PA2 report, `docs/pa2/`, `docs/adr/`, `backend/tests/test_onnx_engine.py`, updated use-case diagram, usability test plan and docs/07 update, edits in docs/05, 06, 08, 09, 11 (each owner commits own files) | Automated: backend 44/44, ML 8/8, `ruff` (22 and 23 December 2026). People: PR #13 reviewed and merged by Arman, PR #14 approved and merged by Sultan (23 December 2026); PR #12 merged by Almukhammed without a review |
| 2026-12-23 | Claude Opus 5.6 | (summary) Request to complete the remaining PA2 files and tasks for the whole team | Thirteen planned tasks in YouTrack (DIP-41…DIP-53); PA2 files of the ML and backend parts added in two pull requests by Almukhammed for review by the owners | Same pull requests, #13 and #14 |
| 2026-12-23 | Claude Opus 5.6 | "так теперь надо это сделать" (attached: MTR assignment) | MTR progress report (draft), `docs/mtr/`, `scripts/demo_check.py`, `scripts/run_demo_mac.command`, `scripts/progress_metrics.py`, `.github/workflows/ci.yml` | Automated: `demo_check.py` 11/11 steps, backend 44/44, ML 8/8 (23 December 2026). People: review in the pull request |
| 2026-12-26 | Claude Opus 5.6 | "сделаешь весь ассик я дам доступ?" (attached: MTR assignment) | MTR progress report brought to 26 December (`docs/mtr/MTR_Progress_Report.docx`), burndown, risk register status; practice questions for the oral review (not in the repository) | Automated: backend 44/44, ML 8/8, `demo_check.py` 11/11 steps, first CI run 68/68 tests with Flutter (26 December 2026). People: review in the pull request |

## Earlier use

| Date | What was done | Prompts |
|------|---------------|---------|
| 2026-12-15 | Backend, ML and mobile code, documentation (`docs/11-ai-usage.md`) | Session started by Sultan on behalf of the team. The prompts were not saved in this repository; they are in the chat history of that session |
| 2026-12-19 | PA1 report | The prompts were not saved in this repository; the use is disclosed in the PA1 report |

From PA2 on, key prompts are added to this file in the same pull request as the result.
