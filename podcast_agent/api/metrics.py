"""Pipeline metrics for Prometheus, read from Postgres when Prometheus scrapes.

The workers aren't instrumented: everything comes from the episode rows (the same
source as the load test) and from RabbitMQ's own metrics (queue depths, consumers).
"""

from prometheus_client.core import GaugeMetricFamily
from prometheus_client.registry import Collector
from sqlalchemy import text

from podcast_agent.common.db.session import engine

WINDOW_MINUTES = 5

STATUS_QUERY = text("SELECT status, count(*) FROM episodes GROUP BY status")
TOTALS_QUERY = text("SELECT (SELECT count(*) FROM users), (SELECT count(*) FROM briefings)")

# Episodes ready in the last minute (the rate: a longer window flattens a burst), and
# the timings of episodes that became ready / were emailed in the last WINDOW_MINUTES.
RECENT_QUERY = text(f"""
SELECT
  (SELECT count(*) FROM episodes WHERE ready_at > now() - interval '1 minute'),
  (SELECT percentile_cont(ARRAY[0.5, 0.95]) WITHIN GROUP
     (ORDER BY extract(epoch FROM ready_at - created_at))
   FROM episodes WHERE ready_at > now() - interval '{WINDOW_MINUTES} minutes'),
  (SELECT percentile_cont(ARRAY[0.5, 0.95]) WITHIN GROUP
     (ORDER BY extract(epoch FROM emailed_at - deliver_at))
   FROM episodes WHERE emailed_at > now() - interval '{WINDOW_MINUTES} minutes')
""")


class EpisodeCollector(Collector):
    def collect(self):
        with engine.connect() as conn:
            users, briefings = conn.execute(TOTALS_QUERY).one()
            by_status = conn.execute(STATUS_QUERY).all()
            ready_count, generation, delay = conn.execute(RECENT_QUERY).one()

        yield GaugeMetricFamily("podcast_users", "Accounts", value=users)
        yield GaugeMetricFamily("podcast_briefings", "Briefings of all users", value=briefings)

        episodes = GaugeMetricFamily("podcast_episodes", "Episodes by status", labels=["status"])
        for status, count in by_status:
            episodes.add_metric([status], count)
        yield episodes

        yield GaugeMetricFamily(
            "podcast_episodes_ready_per_minute",
            "Episodes that became ready in the last minute",
            value=ready_count,
        )
        for name, help_text, values in (
            ("podcast_generation_seconds", "Queued to ready", generation),
            ("podcast_delivery_delay_seconds", "Delivery time to email sent", delay),
        ):
            family = GaugeMetricFamily(
                name, f"{help_text}, last {WINDOW_MINUTES} min", labels=["quantile"]
            )
            for quantile, value in zip(("0.5", "0.95"), values or (), strict=False):
                family.add_metric([quantile], value)
            yield family
