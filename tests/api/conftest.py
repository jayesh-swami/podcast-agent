"""API tests: the app's database session points at the test database (see
tests/conftest.py)."""

import pytest
from fastapi.testclient import TestClient

from podcast_agent.api.dependencies import get_db_session
from podcast_agent.api.main import app

PASSWORD = "password123"


@pytest.fixture
def db(sessions):
    """A session on the emptied test database; the app uses the same database."""

    def test_session():
        with sessions() as session:
            yield session

    app.dependency_overrides[get_db_session] = test_session
    with sessions() as session:
        yield session
    app.dependency_overrides.clear()


@pytest.fixture
def new_user(db):
    """new_user("a@example.com") -> a client signed in as a new account. Each client
    has its own cookies, so two of them are two different users."""

    def make(email: str) -> TestClient:
        # Not `with TestClient(...)`: the startup (MinIO bucket) isn't needed here
        client = TestClient(app)
        response = client.post("/auth/signup", json={"email": email, "password": PASSWORD})
        assert response.status_code == 201, response.text
        return client

    return make
