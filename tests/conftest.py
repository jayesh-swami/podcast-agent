"""Tests that need Postgres use a separate database, <POSTGRES_DB>_test, on the same
server (locally `make db`, in CI a Postgres service). Its tables are emptied before each
test that asks for `sessions`."""

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from podcast_agent.api.settings import settings
from podcast_agent.common.db.models import Base

TEST_DB = f"{settings.postgres_db}_test"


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
def sessions(engine) -> sessionmaker:
    """A session factory on the test database, emptied first."""
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE users, briefings, episodes RESTART IDENTITY CASCADE"))
    return sessionmaker(engine, expire_on_commit=False)
