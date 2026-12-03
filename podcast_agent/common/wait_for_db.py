"""Wait until Postgres accepts connections (used by `make db`)."""

import sys
import time

import psycopg

from podcast_agent.common.settings import CommonSettings

settings = CommonSettings()
for _ in range(60):
    try:
        psycopg.connect(
            host=settings.postgres_host,
            port=settings.postgres_port,
            user=settings.postgres_user,
            password=settings.postgres_password,
            dbname=settings.postgres_db,
            connect_timeout=2,
        ).close()
        print("Postgres is up")
        sys.exit(0)
    except psycopg.OperationalError:
        time.sleep(1)
sys.exit("Postgres did not come up in 60 s")
