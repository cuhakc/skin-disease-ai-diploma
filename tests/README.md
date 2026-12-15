# Tests

Automated tests live next to each module:

| Module | Location | Command | What is covered |
|--------|----------|---------|-----------------|
| Backend | `backend/tests/` | `cd backend && pytest --cov=app` | auth + consent, upload validation, EXIF stripping, access control, history, deletion, rate limiting, headers, catalogue, OpenAPI paths |
| Mobile | `mobile/test/` | `cd mobile && flutter test` | RU/KK/EN key parity, JSON models, photo-quality check, widget flows (register with consent, errors, result, history delete, language switch, account deletion, expired token) |
| ML | `ml/tests/` | `cd ml && pytest` | class config, lesion-level split without leakage, metrics, calibration error, bootstrap CI, train/serve preprocessing parity |

The test report with results and the test-case table is in `docs/08-verification-evaluation-plan.md`.
