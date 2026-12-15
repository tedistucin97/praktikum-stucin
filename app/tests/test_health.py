def test_health_returns_ok(client, monkeypatch):
    monkeypatch.setattr("db.check_postgres", lambda: True)
    monkeypatch.setattr("cache.check_redis", lambda: True)

    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body == {"status": "ok", "postgres": "ok", "redis": "ok"}


def test_health_postgres_unavailable(client, monkeypatch):
    monkeypatch.setattr("db.check_postgres", lambda: False)
    monkeypatch.setattr("cache.check_redis", lambda: True)

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {
        "status": "unavailable",
        "postgres": "unavailable",
        "redis": "ok",
    }


def test_health_redis_unavailable(client, monkeypatch):
    monkeypatch.setattr("db.check_postgres", lambda: True)
    monkeypatch.setattr("cache.check_redis", lambda: False)

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {
        "status": "unavailable",
        "postgres": "ok",
        "redis": "unavailable",
    }


def test_root_has_version(client):
    response = client.get("/")

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "praktikum-url-shortener"
    assert "version" in body
    assert body["version"]
