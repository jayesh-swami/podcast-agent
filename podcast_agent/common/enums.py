from enum import StrEnum


class EpisodeStatus(StrEnum):
    PENDING = "pending"  # created, being generated
    READY = "ready"  # audio stored
    FAILED = "failed"  # gave up; see Episode.error


class Category(StrEnum):
    """What kind of sources the research searches; the user picks it per briefing.
    The values are Tavily's search topics."""

    GENERAL = "general"  # the default: broad, any kind of source
    NEWS = "news"  # current events from mainstream media
    FINANCE = "finance"  # markets, companies, funding
