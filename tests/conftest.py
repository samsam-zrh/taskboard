import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routers.tasks import reset_storage

API_KEY = "test-key-not-a-secret"


@pytest.fixture(autouse=True)
def api_key_env(monkeypatch):
    monkeypatch.setenv("TASKBOARD_API_KEY", API_KEY)


@pytest.fixture
def client():
    reset_storage()
    with TestClient(app) as test_client:
        test_client.headers.update({"X-API-Key": API_KEY})
        yield test_client
    reset_storage()


@pytest.fixture
def anonymous_client():
    return TestClient(app)
