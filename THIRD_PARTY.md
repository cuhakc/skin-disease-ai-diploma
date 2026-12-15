# Third-party components and licences

Licences as declared in each package's metadata / LICENSE file, checked on 15 December 2026. Versions are those pinned in `backend/requirements.txt`, `ml/requirements.txt` and `mobile/pubspec.lock`.

## Data and pretrained weights

| Component | Use | Licence / terms |
|-----------|-----|-----------------|
| HAM10000 [3] (Harvard Dataverse doi:10.7910/DVN/DBW86T; obtained via the Hugging Face mirror `marmal88/skin_cancer`) | Training and evaluation | **CC BY-NC 4.0** — non-commercial use only; attribution to Tschandl et al. The trained model inherits this restriction. Images are not stored in the repository. |
| `mobilenetv3_large_100.ra_in1k` weights (timm, Hugging Face Hub) | ImageNet-pretrained initialisation | Apache-2.0 (timm); trained on ImageNet-1k, whose terms restrict use to non-commercial research |

## Backend (Python)

| Package | Licence |
|---------|---------|
| fastapi | MIT |
| uvicorn | BSD-3-Clause |
| sqlalchemy, alembic | MIT |
| psycopg (+ binary) | LGPL-3.0-only (used as an unmodified library) |
| pydantic, pydantic-settings | MIT |
| email-validator | Unlicense |
| argon2-cffi | MIT |
| PyJWT | MIT |
| python-multipart | Apache-2.0 |
| Pillow | MIT-CMU (HPND) |
| NumPy | BSD-3-Clause (and bundled permissive licences) |
| onnxruntime | MIT |
| PostgreSQL 16 (server, Docker image) | PostgreSQL Licence |

## ML (Python)

| Package | Licence |
|---------|---------|
| torch | BSD-style (PyTorch licence; metadata lists Apache-2.0 components) |
| torchvision | BSD-3-Clause |
| timm | Apache-2.0 |
| scikit-learn | BSD-3-Clause |
| pandas | BSD-3-Clause |
| pyarrow, onnx | Apache-2.0 |

## Mobile (Dart / Flutter)

| Package | Licence |
|---------|---------|
| Flutter SDK, material_ui, image_picker | BSD-3-Clause (The Flutter Authors) |
| http, http_parser, intl | BSD-3-Clause (Dart project authors) |
| provider | MIT |
| flutter_secure_storage | BSD-3-Clause |
| image | MIT |

## Tools (not distributed)

PlantUML (GPL; used only to render diagrams), Docker, Graphviz.
