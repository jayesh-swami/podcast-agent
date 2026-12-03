from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo


def next_run_at(daily_time: time, timezone: str, now: datetime) -> datetime:
    """The next moment (UTC) after `now` when it is `daily_time` in `timezone`.

    Wall-clock time, so 08:00 stays 08:00 across a DST change. If 08:00 doesn't
    exist that day (clocks jump forward), zoneinfo moves it forward by the gap.
    """
    tz = ZoneInfo(timezone)
    today = now.astimezone(tz).date()
    for day in (today, today + timedelta(days=1)):
        candidate = datetime.combine(day, daily_time, tzinfo=tz).astimezone(UTC)
        if candidate > now:
            return candidate
    raise AssertionError("unreachable: tomorrow's run is always after now")


def local_date(moment: datetime, timezone: str) -> date:
    """The calendar date at `moment` in `timezone`: the date an episode is for."""
    return moment.astimezone(ZoneInfo(timezone)).date()
