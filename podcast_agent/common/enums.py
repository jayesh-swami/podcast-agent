from enum import StrEnum


class EpisodeStatus(StrEnum):
    PENDING = "pending"  # created, being generated
    READY = "ready"  # audio stored
    FAILED = "failed"  # gave up; see Episode.error
