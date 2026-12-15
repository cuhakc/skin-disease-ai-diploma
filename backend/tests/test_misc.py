"""Health (NFR-03), class catalogue (FR-09), rate limiting, headers, unit tests."""

from app.catalogue import pick_language
from app.rate_limit import RateLimiter

from .conftest import auth_headers


def test_health_is_public(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok" and r.json()["inference"] == "ready"


def test_classes_catalogue(client):
    h = auth_headers(client)
    r = client.get("/classes", headers=h)
    assert r.status_code == 200
    classes = r.json()
    assert len(classes) == 7
    for c in classes:
        assert c["name_en"] and c["name_ru"] and c["name_kk"]
        assert c["risk_level"] in {"high", "low"}
        assert c["recommendation_text"]
    assert {c["code"] for c in classes if c["risk_level"] == "high"} == {"mel", "bcc", "akiec"}


def test_classes_requires_auth(client):
    assert client.get("/classes").status_code == 401


def test_security_headers(client):
    r = client.get("/health")
    assert r.headers["x-content-type-options"] == "nosniff"
    assert r.headers["x-frame-options"] == "DENY"


def test_login_rate_limit(client, app):
    app.state.settings.rate_limit_login = 3
    app.state.limiter.reset()
    codes = [client.post("/auth/login", json={"email": "x@example.com", "password": "p"}).status_code
             for _ in range(5)]
    assert codes[:3] == [401, 401, 401] and codes[3:] == [429, 429]
    r = client.post("/auth/login", json={"email": "x@example.com", "password": "p"})
    assert r.json()["code"] == "rate_limited" and "retry-after" in r.headers


def test_rate_limiter_window_expires(monkeypatch):
    import app.rate_limit as rl

    t = [100.0]
    monkeypatch.setattr(rl.time, "monotonic", lambda: t[0])
    lim = RateLimiter()
    lim.check("k", 1, 10)
    t[0] += 11
    lim.check("k", 1, 10)  # does not raise


def test_pick_language():
    assert pick_language(None) == "en"
    assert pick_language("ru-RU,ru;q=0.9,en;q=0.8") == "ru"
    assert pick_language("kk-KZ") == "kk"
    assert pick_language("de-DE,fr") == "en"


def test_openapi_lists_all_contract_paths(client):
    paths = client.get("/openapi.json").json()["paths"]
    for p in ["/health", "/auth/register", "/auth/login", "/users/me", "/classes",
              "/diagnoses", "/diagnoses/{id}"]:
        assert p in paths
