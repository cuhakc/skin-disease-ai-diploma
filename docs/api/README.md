# API description

Contract: [`openapi.yaml`](openapi.yaml) (v0.2.0, maintained by hand, validated with `openapi-spec-validator`) and [`openapi.generated.json`](openapi.generated.json) (exported from the code). Interactive docs of a running server: `/docs` (Swagger UI), `/redoc`.

Authentication: `Authorization: Bearer <JWT>` from `POST /auth/login`, except `/health` and `/auth/*`. Language of wording: `Accept-Language: ru | kk | en`.

| Method | Path | Auth | Purpose | Success | Errors |
|--------|------|------|---------|---------|--------|
| GET | `/health` | — | Liveness and model status | 200 | — |
| POST | `/auth/register` | — | Register with consent | 201 User | 409, 422, 429 |
| POST | `/auth/login` | — | Get access token | 200 Token | 401, 422, 429 |
| GET | `/users/me` | ✓ | Own profile | 200 User | 401 |
| DELETE | `/users/me` | ✓ | Delete account, records, consents, images | 204 | 401 |
| GET | `/classes` | ✓ | Class catalogue (7 classes) | 200 [DiseaseClass] | 401 |
| POST | `/diagnoses` | ✓ | Upload photo (multipart field `image`) → preliminary result | 201 Diagnosis | 401, 413, 415, 422, 429, 503 |
| GET | `/diagnoses?limit=&offset=` | ✓ | Own history, newest first | 200 [Diagnosis] | 401, 422 |
| GET | `/diagnoses/{id}` | ✓ | One own record | 200 Diagnosis | 401, 404 |
| GET | `/diagnoses/{id}/image` | ✓ | Stored photo (JPEG, no metadata) | 200 image/jpeg | 401, 404 |
| DELETE | `/diagnoses/{id}` | ✓ | Delete record and photo | 204 | 401, 404 |

Every error body: `{"code": "<machine code>", "message": "<English text>"}`. Codes: `unauthorized`, `invalid_credentials`, `consent_required`, `email_taken`, `validation_error`, `payload_too_large`, `unsupported_media_type`, `invalid_image`, `not_found`, `rate_limited`, `inference_unavailable`.

## Example

```bash
curl -s -X POST localhost:8000/auth/register -H 'Content-Type: application/json' \
  -d '{"email":"demo@example.com","password":"demo-password","display_name":"Demo","consent_data_processing":true}'
TOKEN=$(curl -s -X POST localhost:8000/auth/login -H 'Content-Type: application/json' \
  -d '{"email":"demo@example.com","password":"demo-password"}' | python -c "import sys,json;print(json.load(sys.stdin)['access_token'])")
curl -s -X POST localhost:8000/diagnoses -H "Authorization: Bearer $TOKEN" -H 'Accept-Language: ru' \
  -F "image=@photo.jpg;type=image/jpeg"
```

Response shape (values illustrative of the format only):

```json
{
  "id": "6f1c…", "created_at": "2026-12-15T09:30:00Z",
  "predicted_class": {"id": 6, "code": "nv", "name_en": "Melanocytic nevus", "name_ru": "…", "name_kk": "…",
                      "risk_level": "low", "recommendation_text": "…"},
  "confidence": 0.81,
  "probabilities": {"akiec": 0.01, "bcc": 0.02, "bkl": 0.09, "df": 0.01, "mel": 0.05, "nv": 0.81, "vasc": 0.01},
  "model_version": "mnv3l-ham7-v0.1",
  "low_confidence": false,
  "recommendation": "…",
  "disclaimer": "предварительный результат, не является медицинским диагнозом"
}
```
