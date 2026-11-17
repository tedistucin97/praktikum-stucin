"""Testovi protiv lokalnog PostgreSQL-a i Redisa.

Ne pokreću se u `make test` ni u CI-ju. Lokalno:

    RUN_INTEGRATION=1 python -m pytest -q app/tests/test_integration.py
"""

import pytest

import cache
import db

pytestmark = pytest.mark.integration


def test_health_against_local_services(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "postgres": "ok", "redis": "ok"}


def test_shorten_redirect_and_stats(client):
    created = client.post(
        "/shorten",
        json={"url": "https://example.com/lab03-integracija"},
    )
    assert created.status_code == 201
    body = created.json()
    short_code = body["short_code"]
    original_url = body["original_url"]

    try:
        first = client.get(f"/{short_code}", follow_redirects=False)
        assert first.status_code == 302
        assert first.headers["location"] == original_url
        assert cache.get_cached_url(short_code) == original_url

        second = client.get(f"/{short_code}", follow_redirects=False)
        assert second.status_code == 302
        assert second.headers["location"] == original_url

        stats = client.get(f"/stats/{short_code}")
        assert stats.status_code == 200
        assert stats.json()["visits"] == 2
        assert stats.json()["original_url"] == original_url
        assert cache.get_counter(short_code) == 2

        missing = client.get("/nemaovogkoda", follow_redirects=False)
        assert missing.status_code == 404
    finally:
        _cleanup(short_code)


def _cleanup(short_code: str) -> None:
    with db.connect() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM urls WHERE short_code = %s", (short_code,))
    cache.client().delete(cache.url_key(short_code), cache.counter_key(short_code))
