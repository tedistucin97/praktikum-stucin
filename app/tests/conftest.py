"""Unit testovi ne smiju zvati lokalni PostgreSQL ni Redis.

Integracijski testovi (oznaka integration) rade protiv stvarnih servisa
samo kad je postavljeno RUN_INTEGRATION=1.
"""

import os

import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture(autouse=True)
def block_real_services(monkeypatch, request):
    if request.node.get_closest_marker("integration"):
        if os.getenv("RUN_INTEGRATION") != "1":
            pytest.skip("Set RUN_INTEGRATION=1 to run tests against local PostgreSQL and Redis")
        return None

    def blocked(*args, **kwargs):
        raise RuntimeError("unit test attempted a real database or Redis call")

    monkeypatch.setattr("db.connect", blocked)
    monkeypatch.setattr("db.init_db", lambda: None)
    monkeypatch.setattr("cache.client", blocked)
    return None


@pytest.fixture
def client(block_real_services):
    with TestClient(main.app, follow_redirects=False) as test_client:
        yield test_client
