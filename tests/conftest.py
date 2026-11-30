import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routers.tasks import reset_storage


@pytest.fixture
def client():
    reset_storage()
    with TestClient(app) as test_client:
        yield test_client
    reset_storage()
