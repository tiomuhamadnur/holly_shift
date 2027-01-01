"""Roster business logic (FR-RO-01..04, FR-RO-07, BR-09, BR-11)."""
from datetime import date, timedelta
from itertools import groupby
from zoneinfo import ZoneInfo

from django.db import transaction
from django.utils import timezone
from django.utils.translation import gettext as _

from apps.audit.services import record
from apps.master.models import Personnel, Shift

from .models import RosterEntry

JAKARTA_TZ = ZoneInfo("Asia/Jakarta")
VALID_SHIFTS = {code for code, _ in RosterEntry.ShiftCode.choices}
ASSIGNABLE_SHIFTS = {
    RosterEntry.ShiftCode.S1,
    RosterEntry.ShiftCode.S2,
    RosterEntry.ShiftCode.S3,
    RosterEntry.ShiftCode.OH,
}


class RosterConflictError(Exception):
    """Raised when a roster cell update carries a stale version (BR-09)."""

    def __init__(self, current: RosterEntry):
        self.current = current
        super().__init__(
            _("This roster cell was updated by another user. Please review and try again.")
        )


def _snapshot(entry: RosterEntry) -> dict:
    return {
        "personnel_id": entry.personnel_id,
        "personnel_code": entry.personnel.code,
        "date": entry.date.isoformat(),
        "shift": entry.shift,
        "version": entry.version,
    }


def today_jakarta() -> date:
    """Return today's calendar date in Asia/Jakarta."""
    return timezone.now().astimezone(JAKARTA_TZ).date()


def week_start_for(target: date) -> date:
    """Snap any date to the Monday of its week (FR-RO-01)."""
    return target - timedelta(days=target.weekday())


def week_dates(week_start: date) -> list[date]:
    """Return the 7 dates Monday through Sunday starting at ``week_start``."""
    monday = week_start_for(week_start)
    return [monday + timedelta(days=offset) for offset in range(7)]


def parse_date_param(raw: str | None, fallback: date | None = None) -> date:
    """Parse an ISO YYYY-MM-DD query param, falling back safely."""
    default = fallback if fallback is not None else today_jakarta()
    if not raw:
        return default
    try:
        return date.fromisoformat(raw.strip())
    except ValueError:
        return default


def _validate_shift_code(shift: str, *, allow_off: bool = True) -> str:
    code = (shift or "").strip().upper()
    allowed = VALID_SHIFTS if allow_off else ASSIGNABLE_SHIFTS
    if code not in allowed:
        raise ValueError(_("Invalid shift code: %(code)s") % {"code": shift})
    return code


def _grid_personnel(query: str, personnel_type: str) -> list[Personnel]:
    personnel = Personnel.objects.filter(is_active=True).select_related("team")
    if query:
        from django.db.models import Q

        personnel = personnel.filter(Q(code__icontains=query) | Q(name__icontains=query))
    if personnel_type in {Personnel.Type.ORGANIK, Personnel.Type.TAD}:
        personnel = personnel.filter(type=personnel_type)
    return sorted(
        personnel,
        key=lambda person: (
            person.team is None,
            person.team.name.casefold() if person.team else "",
            person.team.code if person.team else "",
            person.name.casefold(),
            person.code,
        ),
    )


def _grid_rows(personnel: list[Personnel], dates: list[date], entries) -> list[dict]:
    lookup = {(entry.personnel_id, entry.date): entry for entry in entries}
    rows = []
    for person in personnel:
        cells = []
        for day in dates:
            entry = lookup.get((person.pk, day))
            cells.append(
                {
                    "date": day,
                    "shift": entry.shift if entry else RosterEntry.ShiftCode.OFF,
                    "version": entry.version if entry else 0,
                    "entry_id": entry.pk if entry else None,
                    "is_set": entry is not None,
                }
            )
        rows.append({"personnel": person, "cells": cells})
    return rows


def _group_rows_by_team(rows: list[dict]) -> list[dict]:
    groups = []
    for team, team_rows in groupby(rows, key=lambda row: row["personnel"].team):
        members = list(team_rows)
        groups.append({"team": team, "rows": members, "member_count": len(members)})
    return groups


def get_grid_data(
    week_start: date,
    query: str = "",
    personnel_type: str = "",
) -> dict:
    """Build the weekly grid view model (personnel x 7 days) without N+1 queries."""
    monday = week_start_for(week_start)
    dates = week_dates(monday)
    sunday = dates[-1]

    personnel = _grid_personnel(query, personnel_type)
    entries = RosterEntry.objects.filter(
        personnel__in=personnel,
        date__range=(monday, sunday),
    ).only("id", "personnel_id", "date", "shift", "version")
    rows = _grid_rows(personnel, dates, entries)

    return {
        "week_start": monday,
        "week_end": sunday,
        "prev_week": monday - timedelta(days=7),
        "next_week": monday + timedelta(days=7),
        "dates": dates,
        "rows": rows,
        "team_groups": _group_rows_by_team(rows),
        "shift_choices": RosterEntry.ShiftCode.choices,
        "personnel_types": Personnel.Type.choices,
    }


@transaction.atomic
def set_roster_cell(
    personnel: Personnel,
    target_date: date,
    shift: str,
    actor,
    *,
    expected_version: int | None = None,
    force: bool = False,
    request=None,
) -> tuple[RosterEntry, bool]:
    """Create or update one roster cell with optimistic locking and audit logging."""
    code = _validate_shift_code(shift, allow_off=True)
    user = actor if getattr(actor, "is_authenticated", False) else None
    entry = (
        RosterEntry.objects.select_for_update()
        .select_related("personnel")
        .filter(personnel=personnel, date=target_date)
        .first()
    )

    if entry is None:
        if expected_version not in (None, 0) and not force:
            ghost = RosterEntry(
                personnel=personnel,
                date=target_date,
                shift=RosterEntry.ShiftCode.OFF,
                version=0,
            )
            raise RosterConflictError(ghost)
        entry = RosterEntry.objects.create(
            personnel=personnel,
            date=target_date,
            shift=code,
            version=1,
            updated_by=user,
        )
        record(actor, "roster.create", "RosterEntry", entry.pk, None, _snapshot(entry), request)
        return entry, True

    if expected_version is not None and not force and entry.version != expected_version:
        raise RosterConflictError(entry)

    if entry.shift == code:
        return entry, False

    before = _snapshot(entry)
    entry.shift = code
    entry.version += 1
    entry.updated_by = user
    entry.save(update_fields=["shift", "version", "updated_by", "updated_at"])
    record(actor, "roster.update", "RosterEntry", entry.pk, before, _snapshot(entry), request)
    return entry, False


@transaction.atomic
def bulk_fill_roster(
    personnel_ids: list[int],
    start_date: date,
    end_date: date,
    shift: str,
    actor,
    request=None,
) -> dict[str, int]:
    """Fill a shift value across multiple active personnel and a date range."""
    if end_date < start_date:
        raise ValueError(_("End date must be on or after start date."))
    code = _validate_shift_code(shift, allow_off=True)
    people = list(Personnel.objects.filter(pk__in=personnel_ids, is_active=True))
    if not people:
        raise ValueError(_("Select at least one active personnel."))

    stats = {"created": 0, "updated": 0, "unchanged": 0}
    day_count = (end_date - start_date).days + 1
    dates = [start_date + timedelta(days=offset) for offset in range(day_count)]

    existing = {
        (entry.personnel_id, entry.date): entry
        for entry in RosterEntry.objects.select_for_update()
        .select_related("personnel")
        .filter(personnel__in=people, date__range=(start_date, end_date))
    }
    user = actor if getattr(actor, "is_authenticated", False) else None

    for person in people:
        for target_date in dates:
            entry = existing.get((person.pk, target_date))
            if entry is None:
                created = RosterEntry.objects.create(
                    personnel=person,
                    date=target_date,
                    shift=code,
                    version=1,
                    updated_by=user,
                )
                record(
                    actor,
                    "roster.bulk_create",
                    "RosterEntry",
                    created.pk,
                    None,
                    _snapshot(created),
                    request,
                )
                stats["created"] += 1
            elif entry.shift != code:
                before = _snapshot(entry)
                entry.shift = code
                entry.version += 1
                entry.updated_by = user
                entry.save(update_fields=["shift", "version", "updated_by", "updated_at"])
                record(
                    actor,
                    "roster.bulk_update",
                    "RosterEntry",
                    entry.pk,
                    before,
                    _snapshot(entry),
                    request,
                )
                stats["updated"] += 1
            else:
                stats["unchanged"] += 1

    return stats


@transaction.atomic
def copy_previous_week(
    week_start: date,
    actor,
    *,
    overwrite: bool = False,
    request=None,
) -> dict[str, int]:
    """Copy roster entries from the previous week (Mon-Sun) into ``week_start``."""
    target_monday = week_start_for(week_start)
    source_monday = target_monday - timedelta(days=7)
    source_sunday = target_monday - timedelta(days=1)
    target_sunday = target_monday + timedelta(days=6)

    source_entries = list(
        RosterEntry.objects.select_related("personnel").filter(
            date__range=(source_monday, source_sunday),
            personnel__is_active=True,
        )
    )
    target_lookup = {
        (entry.personnel_id, entry.date): entry
        for entry in RosterEntry.objects.select_for_update()
        .select_related("personnel")
        .filter(date__range=(target_monday, target_sunday))
    }
    user = actor if getattr(actor, "is_authenticated", False) else None
    stats = {"created": 0, "updated": 0, "skipped": 0}

    for src in source_entries:
        target_date = src.date + timedelta(days=7)
        existing = target_lookup.get((src.personnel_id, target_date))
        if existing is None:
            created = RosterEntry.objects.create(
                personnel=src.personnel,
                date=target_date,
                shift=src.shift,
                version=1,
                updated_by=user,
            )
            record(
                actor,
                "roster.copy_create",
                "RosterEntry",
                created.pk,
                None,
                _snapshot(created),
                request,
            )
            stats["created"] += 1
        elif overwrite and existing.shift != src.shift:
            before = _snapshot(existing)
            existing.shift = src.shift
            existing.version += 1
            existing.updated_by = user
            existing.save(update_fields=["shift", "version", "updated_by", "updated_at"])
            record(
                actor,
                "roster.copy_update",
                "RosterEntry",
                existing.pk,
                before,
                _snapshot(existing),
                request,
            )
            stats["updated"] += 1
        else:
            stats["skipped"] += 1

    return stats


def get_shift_board_data(target_date: date) -> dict:
    """Build per-shift personnel view data using master Shift definitions (FR-RO-04)."""
    shifts = list(Shift.objects.filter(is_active=True).order_by("order"))
    active_people = list(Personnel.objects.filter(is_active=True).order_by("name", "code"))
    entries = {
        entry.personnel_id: entry
        for entry in RosterEntry.objects.filter(
            date=target_date,
            personnel__in=active_people,
        ).select_related("personnel")
    }

    buckets: dict[str, list[dict]] = {shift.code: [] for shift in shifts}
    off_people: list[dict] = []

    for person in active_people:
        entry = entries.get(person.pk)
        item = {
            "personnel": person,
            "shift": entry.shift if entry else RosterEntry.ShiftCode.OFF,
            "version": entry.version if entry else 0,
        }
        if item["shift"] in buckets:
            buckets[item["shift"]].append(item)
        else:
            off_people.append(item)

    panels = [{"shift": shift, "items": buckets[shift.code]} for shift in shifts]
    return {
        "target_date": target_date,
        "prev_date": target_date - timedelta(days=1),
        "next_date": target_date + timedelta(days=1),
        "week_start": week_start_for(target_date),
        "panels": panels,
        "off_people": off_people,
        "all_personnel": active_people,
    }


def _calendar_shift_selection(shift_codes: list[str] | None) -> tuple[list[Shift], list[str]]:
    shifts = list(Shift.objects.filter(is_active=True).order_by("order"))
    valid_codes = [shift.code for shift in shifts]
    requested = shift_codes or valid_codes
    selected = [code for code in valid_codes if code in requested]
    return shifts, selected or valid_codes


def _calendar_personnel(query: str, personnel_type: str, team_id: str):
    personnel = (
        Personnel.objects.filter(is_active=True)
        .select_related("team")
        .order_by("name", "code")
    )
    if query:
        from django.db.models import Q

        personnel = personnel.filter(
            Q(name__icontains=query)
            | Q(code__icontains=query)
            | Q(team__name__icontains=query)
        )
    if personnel_type in {choice for choice, _ in Personnel.Type.choices}:
        personnel = personnel.filter(type=personnel_type)
    if team_id:
        personnel = personnel.filter(team_id=team_id) if team_id.isdigit() else personnel.none()
    return personnel


def _calendar_layout(
    dates: list[date], shifts: list[Shift], selected: list[str], entries
) -> tuple[list[dict], list[dict]]:
    by_day_shift = {(day, code): [] for day in dates for code in selected}
    for entry in entries:
        by_day_shift[(entry.date, entry.shift)].append(entry.personnel)

    days = []
    for day in dates:
        groups = []
        for shift in shifts:
            if shift.code not in selected:
                continue
            members = by_day_shift[(day, shift.code)]
            groups.append({"shift": shift, "members": members, "count": len(members)})
        days.append(
            {
                "date": day,
                "shift_groups": groups,
                "total": sum(group["count"] for group in groups),
            }
        )

    shift_rows = []
    for shift in shifts:
        if shift.code not in selected:
            continue
        cells = []
        for day in dates:
            members = by_day_shift[(day, shift.code)]
            cells.append({"date": day, "members": members, "count": len(members)})
        shift_rows.append({"shift": shift, "cells": cells})
    return days, shift_rows


def get_roster_calendar_data(
    week_start: date,
    *,
    shift_codes: list[str] | None = None,
    query: str = "",
    personnel_type: str = "",
    team_id: str = "",
) -> dict:
    """Build read-only weekly calendar grouped by shift per day (Mon-Sun)."""
    monday = week_start_for(week_start)
    dates = week_dates(monday)
    shifts, selected = _calendar_shift_selection(shift_codes)
    personnel = _calendar_personnel(query, personnel_type, team_id)
    entries = RosterEntry.objects.filter(
        date__range=(monday, dates[-1]),
        shift__in=selected,
        personnel__in=personnel,
    ).select_related("personnel", "personnel__team")
    days, shift_rows = _calendar_layout(dates, shifts, selected, entries)

    return {
        "week_start": monday,
        "week_end": dates[-1],
        "prev_week": monday - timedelta(days=7),
        "next_week": monday + timedelta(days=7),
        "days": days,
        "shift_rows": shift_rows,
        "shifts": shifts,
        "selected_shifts": selected,
        "selected_shift_set": set(selected),
        "personnel_type": personnel_type,
        "team_id": team_id,
        "query": query,
        "type_choices": Personnel.Type.choices,
    }


@transaction.atomic
def assign_personnel_to_shift(
    personnel: Personnel,
    target_date: date,
    shift_code: str,
    actor,
    request=None,
) -> RosterEntry:
    """Assign a personnel to S1/S2/S3 on ``target_date`` (FR-RO-04)."""
    code = _validate_shift_code(shift_code, allow_off=False)
    entry, _ = set_roster_cell(
        personnel,
        target_date,
        code,
        actor,
        force=True,
        request=request,
    )
    return entry


@transaction.atomic
def remove_personnel_from_shift(
    personnel: Personnel,
    target_date: date,
    actor,
    request=None,
) -> RosterEntry:
    """Remove a personnel from their shift on ``target_date`` by setting OFF."""
    entry, _ = set_roster_cell(
        personnel,
        target_date,
        RosterEntry.ShiftCode.OFF,
        actor,
        force=True,
        request=request,
    )
    return entry


@transaction.atomic
def replace_personnel_in_shift(
    old_personnel: Personnel,
    new_personnel: Personnel,
    target_date: date,
    shift_code: str,
    actor,
    request=None,
) -> tuple[RosterEntry, RosterEntry]:
    """Replace ``old_personnel`` with ``new_personnel`` on a shift (swap if needed)."""
    if old_personnel.pk == new_personnel.pk:
        raise ValueError(_("Choose a different personnel to replace with."))
    code = _validate_shift_code(shift_code, allow_off=False)
    new_existing = RosterEntry.objects.filter(personnel=new_personnel, date=target_date).first()
    old_target = new_existing.shift if new_existing else RosterEntry.ShiftCode.OFF

    old_entry = set_roster_cell(
        old_personnel,
        target_date,
        old_target,
        actor,
        force=True,
        request=request,
    )[0]
    new_entry = set_roster_cell(
        new_personnel,
        target_date,
        code,
        actor,
        force=True,
        request=request,
    )[0]
    return old_entry, new_entry


def _month_bounds(target_date: date) -> tuple[date, date]:
    """Return (grid_start, grid_end) Mon-Sun covering the full month of ``target_date``."""
    first_day = target_date.replace(day=1)
    next_month = date(target_date.year + (target_date.month // 12), (target_date.month % 12) + 1, 1)
    last_day = next_month - timedelta(days=1)
    grid_start = week_start_for(first_day)
    grid_end = week_start_for(last_day) + timedelta(days=6)
    return grid_start, grid_end


def _shift_month(target_date: date, delta: int) -> date:
    """Shift ``target_date`` by ``delta`` months, returning the 1st of that month."""
    month_idx = (target_date.year * 12 + (target_date.month - 1)) + delta
    return date(month_idx // 12, (month_idx % 12) + 1, 1)


def get_my_schedule_data(user, target_date: date, *, mode: str = "week") -> dict:
    """Build personal schedule (month/week/day) with shifts and assigned jobs (FR-RO-06)."""
    from apps.jobs.models import Job

    mode = mode if mode in ("month", "week", "day") else "week"
    today = today_jakarta()
    monday = week_start_for(target_date)
    sunday = monday + timedelta(days=6)

    if mode == "month":
        range_start, range_end = _month_bounds(target_date)
        prev_date = _shift_month(target_date, -1)
        next_date = _shift_month(target_date, 1)
    elif mode == "day":
        range_start = range_end = target_date
        prev_date = target_date - timedelta(days=1)
        next_date = target_date + timedelta(days=1)
    else:
        range_start, range_end = monday, sunday
        prev_date = monday - timedelta(days=7)
        next_date = monday + timedelta(days=7)

    base_ctx = {
        "mode": mode,
        "target_date": target_date,
        "month_date": target_date.replace(day=1),
        "prev_date": prev_date,
        "next_date": next_date,
        "range_start": range_start,
        "range_end": range_end,
        "week_start": monday,
        "week_end": sunday,
        "prev_week": monday - timedelta(days=7),
        "next_week": monday + timedelta(days=7),
        "today": today,
    }

    personnel = getattr(user, "personnel", None)
    if personnel is None:
        return {
            **base_ctx,
            "personnel": None,
            "days": [],
            "month_weeks": [],
            "selected_day": None,
            "summary": {"working_days": 0, "off_days": 0, "total_jobs": 0},
        }

    shift_meta = {s.code: s for s in Shift.objects.filter(is_active=True)}
    entries = {
        e.date: e
        for e in RosterEntry.objects.filter(
            personnel=personnel,
            date__range=(range_start, range_end),
        )
    }
    jobs_by_date: dict[date, list[Job]] = {}
    assigned_jobs = (
        Job.objects.filter(
            assignees__personnel=personnel,
            work_date__range=(range_start, range_end),
        )
        .select_related("shift", "equipment", "functional_location")
        .distinct()
        .order_by("work_date", "shift__order", "number")
    )
    for job in assigned_jobs:
        jobs_by_date.setdefault(job.work_date, []).append(job)

    days = []
    working_days = 0
    off_days = 0
    total_jobs = 0
    cur = range_start
    while cur <= range_end:
        entry = entries.get(cur)
        code = entry.shift if entry else RosterEntry.ShiftCode.OFF
        day_jobs = jobs_by_date.get(cur, [])
        in_month = cur.month == target_date.month and cur.year == target_date.year
        if mode != "month" or in_month:
            if code == RosterEntry.ShiftCode.OFF:
                off_days += 1
            else:
                working_days += 1
            total_jobs += len(day_jobs)
        days.append(
            {
                "date": cur,
                "shift": code,
                "shift_meta": shift_meta.get(code),
                "is_today": cur == today,
                "in_month": in_month,
                "jobs": day_jobs,
            }
        )
        cur += timedelta(days=1)

    month_weeks = [days[i : i + 7] for i in range(0, len(days), 7)] if mode == "month" else []
    selected_day = days[0] if mode == "day" and days else None

    return {
        **base_ctx,
        "personnel": personnel,
        "days": days,
        "month_weeks": month_weeks,
        "selected_day": selected_day,
        "summary": {
            "working_days": working_days,
            "off_days": off_days,
            "total_jobs": total_jobs,
        },
    }


@transaction.atomic
def assign_team_to_shift(
    *,
    team,
    shift: str,
    start_date: date,
    end_date: date,
    overwrite: bool = False,
    actor=None,
    request=None,
) -> dict[str, int]:
    """Copy a team's active members into RosterEntry rows for a date range (snapshot).

    Existing entries are skipped when ``overwrite=False`` so manual backup/overtime
    adjustments are never silently overwritten.
    """
    code = _validate_shift_code(shift, allow_off=True)
    if end_date < start_date:
        start_date, end_date = end_date, start_date

    members = list(team.members.filter(is_active=True).order_by("pk"))
    if not members:
        return {"created": 0, "updated": 0, "skipped": 0, "member_count": 0}

    target_dates = [
        start_date + timedelta(days=offset)
        for offset in range((end_date - start_date).days + 1)
    ]
    existing = {
        (entry.personnel_id, entry.date): entry
        for entry in RosterEntry.objects.filter(
            personnel__in=members,
            date__range=(start_date, end_date),
        )
    }

    created = 0
    updated = 0
    skipped = 0
    for person in members:
        for day in target_dates:
            current = existing.get((person.pk, day))
            if current is None:
                RosterEntry.objects.create(
                    personnel=person,
                    date=day,
                    shift=code,
                    updated_by=actor,
                )
                created += 1
            elif overwrite:
                if current.shift != code:
                    current.shift = code
                    current.version += 1
                    current.updated_by = actor
                    current.save(update_fields=["shift", "version", "updated_by", "updated_at"])
                    updated += 1
                else:
                    skipped += 1
            else:
                skipped += 1

    record(
        actor,
        "roster.team_assign",
        "Team",
        team.pk,
        after={
            "team_code": team.code,
            "shift": code,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "overwrite": overwrite,
            "created": created,
            "updated": updated,
            "skipped": skipped,
        },
        request=request,
    )
    from apps.dashboard.services import publish_dashboard_event

    publish_dashboard_event("roster", {"team": team.code, "shift": code})
    return {
        "created": created,
        "updated": updated,
        "skipped": skipped,
        "member_count": len(members),
    }
