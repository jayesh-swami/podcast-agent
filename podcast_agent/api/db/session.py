from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from podcast_agent.api.settings import settings

engine = create_engine(settings.database_url)

# expire_on_commit=False so objects stay readable after the session closes
SessionLocal = sessionmaker(engine, expire_on_commit=False)
