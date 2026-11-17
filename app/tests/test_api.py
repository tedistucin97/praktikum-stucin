from datetime import datetime, timezone


def test_shorten_success(client, monkeypatch):
    stored = {}

    def fake_insert(short_code, original_url):
        stored["short_code"] = short_code
        stored["original_url"] = original_url

    monkeypatch.setattr("db.insert_url", fake_insert)

    response = client.post(
        "/shorten",
        json={"url": "https://example.com/neka-dugacka-adresa"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["short_code"] == stored["short_code"]
    assert body["short_url"].endswith("/" + body["short_code"])
    assert body["original_url"].startswith("https://example.com/neka-dugacka-adresa")
    assert stored["original_url"] == body["original_url"]


def test_shorten_invalid_url(client, monkeypatch):
    def fail_insert(short_code, original_url):
        raise AssertionError("invalid url must not be stored")

    monkeypatch.setattr("db.insert_url", fail_insert)

    response = client.post("/shorten", json={"url": "nije-url"})

    assert response.status_code == 422


def test_redirect_success(client, monkeypatch):
    cached = {}

    monkeypatch.setattr("cache.get_cached_url", lambda short_code: None)
    monkeypatch.setattr(
        "db.get_url",
        lambda short_code: {
            "short_code": short_code,
            "original_url": "https://example.com/cilj",
            "visits": 0,
            "created_at": datetime.now(timezone.utc),
        },
    )
    monkeypatch.setattr("db.increment_visits", lambda short_code: 1)
    monkeypatch.setattr("cache.incr_counter", lambda short_code: 1)

    def remember(short_code, original_url):
        cached["short_code"] = short_code
        cached["original_url"] = original_url

    monkeypatch.setattr("cache.set_cached_url", remember)

    response = client.get("/abc123", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["location"] == "https://example.com/cilj"
    assert cached == {"short_code": "abc123", "original_url": "https://example.com/cilj"}


def test_redirect_uses_cache(client, monkeypatch):
    def fail_get(short_code):
        raise AssertionError("database must not be read on a cache hit")

    monkeypatch.setattr("cache.get_cached_url", lambda short_code: "https://example.com/cache")
    monkeypatch.setattr("db.get_url", fail_get)
    monkeypatch.setattr("db.increment_visits", lambda short_code: 2)
    monkeypatch.setattr("cache.incr_counter", lambda short_code: 2)

    response = client.get("/abc123", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["location"] == "https://example.com/cache"


def test_redirect_repairs_redis_counter(client, monkeypatch):
    repaired = {}

    monkeypatch.setattr("cache.get_cached_url", lambda short_code: "https://example.com/cilj")
    monkeypatch.setattr("db.increment_visits", lambda short_code: 8)
    monkeypatch.setattr("cache.incr_counter", lambda short_code: 1)

    def remember(short_code, visits):
        repaired["short_code"] = short_code
        repaired["visits"] = visits

    monkeypatch.setattr("cache.set_counter", remember)

    response = client.get("/abc123", follow_redirects=False)

    assert response.status_code == 302
    assert repaired == {"short_code": "abc123", "visits": 8}


def test_redirect_missing(client, monkeypatch):
    monkeypatch.setattr("cache.get_cached_url", lambda short_code: None)
    monkeypatch.setattr("db.get_url", lambda short_code: None)

    response = client.get("/nemaovog", follow_redirects=False)

    assert response.status_code == 404


def test_stats(client, monkeypatch):
    created = datetime(2026, 11, 17, 12, 0, tzinfo=timezone.utc)
    monkeypatch.setattr(
        "db.get_url",
        lambda short_code: {
            "short_code": short_code,
            "original_url": "https://example.com/cilj",
            "visits": 4,
            "created_at": created,
        },
    )

    response = client.get("/stats/abc123")

    assert response.status_code == 200
    body = response.json()
    assert body["short_code"] == "abc123"
    assert body["original_url"] == "https://example.com/cilj"
    assert body["visits"] == 4
    assert body["created_at"].startswith("2026-11-17T12:00:00")


def test_stats_missing(client, monkeypatch):
    monkeypatch.setattr("db.get_url", lambda short_code: None)

    response = client.get("/stats/nemaovog")

    assert response.status_code == 404
