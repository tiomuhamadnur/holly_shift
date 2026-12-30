"""Operational day and active shift helpers (BR-01, BR-02).

All shift windows are read from ``master.Shift`` rather than hardcoded so admins
can adjust shift hours safely. Falls back to standard 06:00 boundary only when
no Shift rows exist yet.
"""
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from apps.master.models import Shift

JAKARTA_TZ = ZoneInfo("Asia/Jakarta")
DEFAULT_DAY_START = time(6, 0)


def to_jakarta(dt: datetime) -> datetime:
    """Convert an aware (or naive UTC) datetime into Asia/Jakarta."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=ZoneInfo("UTC"))
    return dt.astimezone(JAKARTA_TZ)


def _load_shifts(shifts: list[Shift] | None = None) -> list[Shift]:
    if shifts is not None:
        return list(shifts)
    return list(Shift.objects.filter(is_active=True).order_by("order"))


def _time_in_shift(current_time: time, shift: Shift) -> bool:
    """Return True when ``current_time`` falls inside ``[start_time, end_time)``."""
    if shift.spans_midnight:
        return current_time >= shift.start_time or current_time < shift.end_time
    return shift.start_time <= current_time < shift.end_time


def operational_date(dt: datetime, shifts: list[Shift] | None = None) -> date:
    """Return the operational date for ``dt`` (starts at Shift 1 start time).

    Times before Shift 1 start (e.g. 00:00–05:59 WIB) belong to the previous
    operational day so Shift 3 stays on the day it started.
    """
    local_dt = to_jakarta(dt)
    active = _load_shifts(shifts)
    day_start = active[0].start_time if active else DEFAULT_DAY_START
    if local_dt.time() < day_start:
        return local_dt.date() - timedelta(days=1)
    return local_dt.date()


def active_shifts(dt: datetime, shifts: list[Shift] | None = None) -> list[Shift]:
    """Return every active shift covering ``dt`` (two during overlap windows)."""
    local_time = to_jakarta(dt).time().replace(second=0, microsecond=0)
    return [shift for shift in _load_shifts(shifts) if _time_in_shift(local_time, shift)]


def next_shift_slot(
    work_date: date,
    shift: Shift,
    shifts: list[Shift] | None = None,
) -> tuple[date, Shift]:
    """Return ``(next_date, next_shift)`` in circular order (last wraps to first + 1 day)."""
    ordered = _load_shifts(shifts)
    if not ordered:
        raise ValueError("No active shifts configured.")
    idx = next((i for i, item in enumerate(ordered) if item.pk == shift.pk), None)
    if idx is None:
        raise ValueError(f"Shift {shift.code} is not active.")
    if idx + 1 < len(ordered):
        return work_date, ordered[idx + 1]
    return work_date + timedelta(days=1), ordered[0]
