"""API tests against a real Postgres: a separate database, <POSTGRES_DB>_test, on the
same server (locally `make db`; in CI a Postgres service). Tables are emptied before
each test."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from podcast_agent.api.db.models import Base
from podcast_agent.api.dependencies import get_db_session
from podcast_agent.api.main import app
from podcast_agent.api.settings import settings

TEST_DB = f"{settings.postgres_db}_test"
PASSWORD = "password123"


@pytest.fixture(scope="session")
def engine():
    admin = create_engine(settings.database_url, isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        exists = conn.scalar(text("SELECT 1 FROM pg_database WHERE datname = :n"), {"n": TEST_DB})
        if not exists:
            conn.execute(text(f'CREATE DATABASE "{TEST_DB}"'))
    admin.dispose()

    engine = create_engine(settings.database_url.set(database=TEST_DB))
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def db(engine):
    """A session on the test database, emptied first; also used by the app."""
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE users, briefings, episodes RESTART IDENTITY CASCADE"))
    make_session = sessionmaker(engine, expire_on_commit=False)

    def test_session():
        with make_session() as session:
            yield session

    app.dependency_overrides[get_db_session] = test_session
    with make_session() as session:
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
