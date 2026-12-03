from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from podcast_agent.api.settings import settings

# pre_ping: check a pooled connection before use, so a Postgres restart costs no failed request
engine = create_engine(settings.database_url, pool_pre_ping=True)

# expire_on_commit=False so objects stay readable after the session closes
SessionLocal = sessionmaker(engine, expire_on_commit=False)
