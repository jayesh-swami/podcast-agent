import zoneinfo
from datetime import UTC, date, datetime, time

import pytest

from podcast_agent.common.schedule import local_date, next_run_at


def utc(*args) -> datetime:
    return datetime(*args, tzinfo=UTC)


def test_later_today():
    # 02:00 UTC is 07:30 in Kolkata, so 08:00 is still ahead today (02:30 UTC)
    assert next_run_at(time(8, 0), "Asia/Kolkata", utc(2026, 12, 3, 2, 0)) == utc(
        2026, 12, 3, 2, 30
    )


def test_already_passed_today_moves_to_tomorrow():
    assert next_run_at(time(8, 0), "Asia/Kolkata", utc(2026, 12, 3, 3, 0)) == utc(
        2026, 12, 4, 2, 30
    )


def test_exactly_now_is_not_next():
    # A run that just started must not be scheduled again for the same moment
    assert next_run_at(time(8, 0), "Asia/Kolkata", utc(2026, 12, 3, 2, 30)) == utc(
        2026, 12, 4, 2, 30
    )


def test_local_date_is_tomorrow_when_utc_is_still_today():
    # 20:00 UTC on 3 Dec is already 4 Dec in Kolkata (UTC+5:30)
    assert local_date(utc(2026, 12, 3, 20, 0), "Asia/Kolkata") == date(2026, 12, 4)


def test_wall_clock_time_kept_across_dst():
    # Berlin switches to summer time on 29 Mar 2026: 08:00 is 07:00 UTC before, 06:00 after
    assert next_run_at(time(8, 0), "Europe/Berlin", utc(2026, 3, 28, 12, 0)) == utc(
        2026, 3, 29, 6, 0
    )


def test_time_skipped_by_dst_still_runs_that_day():
    # 02:30 doesn't exist in Berlin on 29 Mar 2026 (02:00 jumps to 03:00); it still runs once
    run = next_run_at(time(2, 30), "Europe/Berlin", utc(2026, 3, 28, 12, 0))
    assert run.date() == date(2026, 3, 29)


@pytest.fixture
def no_system_timezones():
    """Hide the operating system's timezone files, so only the tzdata package is left."""
    system_paths = zoneinfo.TZPATH
    zoneinfo.reset_tzpath(to=[])
    zoneinfo.ZoneInfo.clear_cache()
    yield
    zoneinfo.reset_tzpath(to=system_paths)


def test_old_names_known_without_the_system_files(no_system_timezones):
    # Old names that browsers can still send. Debian's own list leaves them out.
    old_names = {"Asia/Calcutta", "Asia/Katmandu", "Asia/Saigon", "Europe/Kiev"}
    assert old_names <= zoneinfo.available_timezones()


def test_old_and_new_name_run_at_the_same_moment(no_system_timezones):
    now = utc(2026, 12, 3, 2, 0)
    assert next_run_at(time(8, 0), "Asia/Calcutta", now) == next_run_at(
        time(8, 0), "Asia/Kolkata", now
    )
