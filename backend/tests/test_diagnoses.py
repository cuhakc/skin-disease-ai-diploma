"""FR-02..FR-07, FR-11, NFR-02, NFR-05."""

import io
import uuid

from PIL import Image

from .conftest import auth_headers, make_image, upload


def test_upload_returns_full_result_with_disclaimer(client):
    h = auth_headers(client)
    r = upload(client, h)
    assert r.status_code == 201, r.text
    body = r.json()
    codes = {c["code"] for c in client.get("/classes", headers=h).json()}
    assert set(body["probabilities"]) == codes                      # FR-04
    assert abs(sum(body["probabilities"].values()) - 1) < 1e-3
    assert body["predicted_class"]["code"] == max(body["probabilities"], key=body["probabilities"].get)
    assert body["confidence"] == max(body["probabilities"].values())
    assert body["recommendation"]                                   # FR-06
    assert body["disclaimer"] == "preliminary result, not a medical diagnosis"  # FR-07
    assert body["model_version"].startswith("mock")


def test_png_accepted(client):
    h = auth_headers(client)
    assert upload(client, h, make_image("PNG"), "image/png", "a.png").status_code == 201


def test_localised_wording(client):
    h = auth_headers(client)
    r = client.post("/diagnoses", headers={**h, "Accept-Language": "ru-RU,ru;q=0.9"},
                    files={"image": ("p.jpg", make_image(), "image/jpeg")})
    assert r.json()["disclaimer"] == "предварительный результат, не является медицинским диагнозом"
    r = client.get("/diagnoses", headers={**h, "Accept-Language": "kk"})
    assert r.json()[0]["disclaimer"] == "алдын ала нәтиже, медициналық диагноз емес"


def test_unsupported_type_415(client):
    h = auth_headers(client)
    r = upload(client, h, b"GIF89a....", "image/gif", "a.gif")
    assert r.status_code == 415 and r.json()["code"] == "unsupported_media_type"


def test_declared_jpeg_but_actually_gif_415(client):
    h = auth_headers(client)
    buf = io.BytesIO()
    Image.new("RGB", (64, 64)).save(buf, format="GIF")
    r = upload(client, h, buf.getvalue(), "image/jpeg")
    assert r.status_code == 415


def test_garbage_bytes_422(client):
    h = auth_headers(client)
    r = upload(client, h, b"this is not an image at all", "image/jpeg")
    assert r.status_code == 422 and r.json()["code"] == "invalid_image"


def test_empty_file_422(client):
    h = auth_headers(client)
    assert upload(client, h, b"", "image/jpeg").status_code == 422


def test_too_small_image_422(client):
    h = auth_headers(client)
    assert upload(client, h, make_image(size=(10, 10))).status_code == 422


def test_over_limit_413(client, settings):
    h = auth_headers(client)
    big = make_image("PNG", size=(800, 800))
    import os
    big = big + os.urandom(settings.max_upload_bytes)  # guaranteed above the limit
    r = upload(client, h, big, "image/png", "big.png")
    assert r.status_code == 413 and r.json()["code"] == "payload_too_large"


def test_upload_requires_auth(client):
    r = client.post("/diagnoses", files={"image": ("p.jpg", make_image(), "image/jpeg")})
    assert r.status_code == 401


def test_exif_and_gps_are_stripped(client, app):
    h = auth_headers(client)
    data = make_image(exif=True)
    assert Image.open(io.BytesIO(data)).getexif()  # precondition: input has EXIF
    rec = upload(client, h, data).json()
    img = client.get(f"/diagnoses/{rec['id']}/image", headers=h)
    assert img.status_code == 200 and img.headers["content-type"] == "image/jpeg"
    stored = Image.open(io.BytesIO(img.content))
    assert len(stored.getexif()) == 0


def test_history_lists_only_own_records_newest_first(client):
    a = auth_headers(client, "a@example.com")
    b = auth_headers(client, "b@example.com")
    ids_a = [upload(client, a, make_image(color=(i * 40, 10, 10))).json()["id"] for i in range(3)]
    upload(client, b)
    hist = client.get("/diagnoses", headers=a).json()
    assert [d["id"] for d in hist] == list(reversed(ids_a))
    assert all(d["disclaimer"] for d in hist)
    assert len(client.get("/diagnoses?limit=2", headers=a).json()) == 2
    assert len(client.get("/diagnoses?limit=2&offset=2", headers=a).json()) == 1
    assert client.get("/diagnoses?limit=0", headers=a).status_code == 422


def test_foreign_and_missing_records_return_404(client):
    a = auth_headers(client, "a@example.com")
    b = auth_headers(client, "b@example.com")
    rid = upload(client, a).json()["id"]
    assert client.get(f"/diagnoses/{rid}", headers=a).status_code == 200
    for path in (f"/diagnoses/{rid}", f"/diagnoses/{rid}/image"):
        assert client.get(path, headers=b).status_code == 404
    assert client.delete(f"/diagnoses/{rid}", headers=b).status_code == 404
    assert client.get(f"/diagnoses/{uuid.uuid4()}", headers=a).status_code == 404
    assert client.get(f"/diagnoses/{rid}", headers=a).status_code == 200  # still there


def test_delete_record_removes_row_and_file(client, settings):
    h = auth_headers(client)
    rid = upload(client, h).json()["id"]
    files_before = list(settings.upload_dir.iterdir())
    assert len(files_before) == 1
    assert client.delete(f"/diagnoses/{rid}", headers=h).status_code == 204
    assert client.get(f"/diagnoses/{rid}", headers=h).status_code == 404
    assert list(settings.upload_dir.iterdir()) == []


def test_delete_account_removes_everything(client, app, settings):
    from sqlalchemy import func, select

    from app.models import Consent, DiagnosisRecord, User

    h = auth_headers(client)
    for i in range(2):
        upload(client, h, make_image(color=(i, i, i)))
    assert client.delete("/users/me", headers=h).status_code == 204
    assert client.get("/users/me", headers=h).status_code == 401
    assert list(settings.upload_dir.iterdir()) == []
    with app.state.db.SessionLocal() as s:
        for model in (User, Consent, DiagnosisRecord):
            assert s.scalar(select(func.count()).select_from(model)) == 0


def test_inference_unavailable_503(client, app):
    h = auth_headers(client)
    app.state.engine = None
    r = upload(client, h)
    assert r.status_code == 503 and r.json()["code"] == "inference_unavailable"


def test_low_confidence_gives_stronger_recommendation(client, app):
    """Top probability 0.45 < 0.5 and high-risk sum 0.10 < referral threshold."""
    _fixed_engine(app, {
        "akiec": 0.0, "bcc": 0.05, "bkl": 0.35, "df": 0.05, "mel": 0.05, "nv": 0.45, "vasc": 0.05
    })
    h = auth_headers(client)
    body = upload(client, h).json()
    assert body["low_confidence"] is True
    assert "not confident" in body["recommendation"]

def _fixed_engine(app, probs):
    from app.inference.base import Prediction

    class Fixed:
        model_version = "mock-fixed"

        def predict(self, image):
            return Prediction(dict(probs), self.model_version)

    app.state.engine = Fixed()


def test_referral_rule_overrides_benign_top_class(client, app):
    """Top class nv (0.60, benign) but mel+bcc = 0.38 >= 0.35 -> high-risk recommendation."""
    _fixed_engine(app, {
        "akiec": 0.0, "bcc": 0.08, "bkl": 0.01, "df": 0.0, "mel": 0.30, "nv": 0.60, "vasc": 0.01
    })
    h = auth_headers(client)
    body = upload(client, h).json()
    assert body["predicted_class"]["code"] == "nv"
    assert body["low_confidence"] is False
    assert abs(body["high_risk_probability"] - 0.38) < 1e-6
    assert body["recommendation"] == app.state.catalogue.recommendation("high", "en")


def test_benign_result_below_referral_threshold(client, app):
    _fixed_engine(app, {
        "akiec": 0.0, "bcc": 0.05, "bkl": 0.05, "df": 0.0, "mel": 0.10, "nv": 0.80, "vasc": 0.0
    })
    h = auth_headers(client)
    body = upload(client, h).json()
    assert body["recommendation"] == app.state.catalogue.recommendation("low", "en")
    assert abs(body["high_risk_probability"] - 0.15) < 1e-6
