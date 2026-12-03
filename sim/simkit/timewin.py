"""Time convention (design §5; R3.3; OQ-15).

SUMO time t (seconds) = seconds since 00:00 Malaysia time (UTC+8) on the study's notional day,
continuing past 86,400 after midnight. Nothing here reads the container's time zone: the offset
is a fixed timezone object, so results do not depend on TZ.
"""

import re
from datetime import UTC, date, datetime, time, timedelta, timezone

DAY_S = 86_400
MYT = timezone(timedelta(hours=8), "MYT")

_HHMM = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)$")


def hhmm_to_seconds(value: str) -> int:
    """'HH:MM' (Malaysia local time) to seconds since 00:00."""
    m = _HHMM.match(value)
    if not m:
        raise ValueError(f"not a time of day in HH:MM form: {value!r}")
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60


def window_to_sumo(start: str, end: str) -> tuple[int, int]:
    """Study window to SUMO (begin, end). A window that crosses midnight ends after 86,400.

    22:00 to 04:00 gives (79200, 100800). Equal start and end is invalid.
    """
    begin = hhmm_to_seconds(start)
    stop = hhmm_to_seconds(end)
    if stop == begin:
        raise ValueError(f"window start and end are equal: {start}")
    if stop < begin:
        stop += DAY_S
    return begin, stop


def sumo_to_local(t: float, day: date) -> datetime:
    """SUMO seconds to an aware Malaysia-time datetime on the study's notional day."""
    return datetime.combine(day, time(0), tzinfo=MYT) + timedelta(seconds=t)


def sumo_to_utc(t: float, day: date) -> datetime:
    """SUMO seconds to an aware UTC datetime (local time minus 8 hours)."""
    return sumo_to_local(t, day).astimezone(UTC)


def local_to_sumo(moment: datetime, day: date) -> float:
    """An aware datetime back to SUMO seconds relative to 00:00 MYT on `day`."""
    if moment.tzinfo is None:
        raise ValueError("datetime must be timezone-aware")
    origin = datetime.combine(day, time(0), tzinfo=MYT)
    return (moment - origin).total_seconds()
