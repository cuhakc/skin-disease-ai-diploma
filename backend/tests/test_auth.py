"""FR-01, FR-10: registration with consent, login, profile."""

from sqlalchemy import select

from app.models import Consent, User

from .conftest import auth_headers, register


def test_register_stores_user_and_consent(client, app):
    r = register(client)
    assert r.status_code == 201
    body = r.json()
    assert body["email"] == "user@example.com" and body["is_active"] is True
    assert "password" not in str(body)
    with app.state.db.SessionLocal() as s:
        user = s.scalar(select(User))
        consent = s.scalar(select(Consent))
        assert user.password_hash.startswith("$argon2id$")
        assert consent.user_id == user.id
        assert consent.consent_type == "data_processing"
        assert consent.policy_version == app.state.settings.consent_policy_version
        assert consent.granted_at is not None


def test_register_without_consent_is_rejected_422(client, app):
    r = register(client, consent=False)
    assert r.status_code == 422
    assert r.json()["code"] == "consent_required"
    with app.state.db.SessionLocal() as s:
        assert s.scalar(select(User)) is None


def test_register_duplicate_email_409_case_insensitive(client):
    assert register(client).status_code == 201
    r = register(client, email="USER@example.com")
    assert r.status_code == 409 and r.json()["code"] == "email_taken"


def test_register_validation_errors(client):
    r = client.post("/auth/register", json={"email": "not-an-email", "password": "short",
                                            "display_name": "x", "consent_data_processing": True})
    assert r.status_code == 422
    assert set(r.json()) == {"code", "message"}


def test_login_success_and_token_shape(client):
    register(client)
    r = client.post("/auth/login", json={"email": "user@example.com", "password": "password123"})
    assert r.status_code == 200
    body = r.json()
    assert body["token_type"] == "Bearer" and body["expires_in"] > 0 and body["access_token"]


def test_login_wrong_password_and_unknown_user_401(client):
    register(client)
    for email, pw in [("user@example.com", "wrong-password"), ("nobody@example.com", "password123")]:
        r = client.post("/auth/login", json={"email": email, "password": pw})
        assert r.status_code == 401 and r.json()["code"] == "invalid_credentials"


def test_users_me_requires_auth(client):
    assert client.get("/users/me").status_code == 401
    r = client.get("/users/me", headers={"Authorization": "Bearer garbage"})
    assert r.status_code == 401 and r.json()["code"] == "unauthorized"


def test_users_me_returns_profile(client):
    h = auth_headers(client)
    r = client.get("/users/me", headers=h)
    assert r.status_code == 200 and r.json()["email"] == "user@example.com"


def test_expired_token_rejected(client, settings):
    import uuid

    from app.security import create_access_token

    register(client)
    token = create_access_token(uuid.uuid4(), settings.secret_key, settings.jwt_algorithm, -1)
    assert client.get("/users/me", headers={"Authorization": f"Bearer {token}"}).status_code == 401


def test_token_signed_with_other_key_rejected(client, app):
    from app.security import create_access_token

    h = auth_headers(client)
    me = client.get("/users/me", headers=h).json()
    import uuid
    forged = create_access_token(uuid.UUID(me["id"]), "another-secret-another-secret-123456", "HS256", 5)
    assert client.get("/users/me", headers={"Authorization": f"Bearer {forged}"}).status_code == 401
