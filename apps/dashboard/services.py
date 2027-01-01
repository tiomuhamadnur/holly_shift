"""Dashboard aggregation and realtime publish helpers (FR-DB-01..06, BR-07)."""
from __future__ import annotations

import json
import logging
import secrets
from datetime import date
from typing import Any

from django.utils import timezone

from apps.core.models import SystemSetting
from apps.core.time import active_shifts, operational_date
from apps.jobs.carry_over import compute_completion_percent
from apps.jobs.models import Job
from apps.master.models import Shift
from apps.roster.models import RosterEntry

logger = logging.getLogger(__name__)

DASHBOARD_CHANNEL = "dashboard:updates"


def rotate_display_token() -> str:
    """Generate and persist a new revocable token for public room display."""
    setting = SystemSetting.load()
    token = secrets.token_urlsafe(32)
    setting.display_token = token
    setting.save(update_fields=["display_token", "updated_at"])
    return token


def revoke_display_token() -> None:
    """Clear the room display token so existing share links stop working."""
    setting = SystemSetting.load()
    setting.display_token = ""
    setting.save(update_fields=["display_token", "updated_at"])


def _redis_client():
    """Return a Redis client from django-redis, or None when unavailable."""
    try:
        from django_redis import get_redis_connection

        return get_redis_connection("default")
    except Exception:
        return None


def publish_dashboard_event(kind: str, payload: dict[str, Any] | None = None) -> None:
    """Publish a dashboard refresh event. No-op when Redis is unavailable."""
    client = _redis_client()
    if client is None:
        return
    message = json.dumps({"kind": kind, **(payload or {})}, default=str)
    try:
        client.publish(DASHBOARD_CHANNEL, message)
    except Exception:
        logger.warning("dashboard publish failed", exc_info=True)


def _status_counts(jobs: list[Job]) -> dict[str, int]:
    counts = {status: 0 for status in Job.Status.values}
    for job in jobs:
        counts[job.status] = counts.get(job.status, 0) + 1
    return counts


def _readiness_percent(jobs: list[Job]) -> float | None:
    total = 0
    ready = 0
    for job in jobs:
        for item in job.material_items.all():
            total += 1
            if item.is_ready:
                ready += 1
        for item in job.tool_items.all():
            total += 1
            if item.is_ready:
                ready += 1
    if total == 0:
        return None
    return round(ready / total * 100, 1)


def _personnel_by_shift(
    target_date: date, shift_codes: list[str]
) -> dict[str, list[dict[str, str]]]:
    entries = (
        RosterEntry.objects.filter(date=target_date, shift__in=shift_codes)
        .select_related("personnel")
        .order_by("shift", "personnel__name", "personnel__code")
    )
    result: dict[str, list[dict[str, str]]] = {code: [] for code in shift_codes}
    for entry in entries:
        person = entry.personnel
        result.setdefault(entry.shift, []).append(
            {
                "code": person.code,
                "name": person.name,
                "type": person.type,
            }
        )
    return result


def dashboard_snapshot(
    *,
    target_date: date | None = None,
    shift_code: str | None = None,
    now=None,
) -> dict[str, Any]:
    """Aggregate dashboard KPIs for an operational day/scope (BR-07, FR-DB-05)."""
    now = now or timezone.now()
    op_date = target_date or operational_date(now)
    current_shifts = list(active_shifts(now))

    jobs_qs = (
        Job.objects.filter(work_date=op_date)
        .select_related("shift", "equipment", "functional_location")
        .prefetch_related("assignees__personnel", "material_items", "tool_items")
        .order_by("shift__order", "number")
    )
    all_shifts = list(Shift.objects.filter(is_active=True).order_by("order", "code"))
    selected_shift = None
    if shift_code:
        selected_shift = next((s for s in all_shifts if s.code == shift_code), None)
        if selected_shift:
            jobs_qs = jobs_qs.filter(shift=selected_shift)

    jobs = list(jobs_qs)
    counts = _status_counts(jobs)
    all_shift_codes = [s.code for s in all_shifts]
    active_shift_ids = {s.pk for s in current_shifts}
    personnel_map = _personnel_by_shift(op_date, all_shift_codes)

    def _build_panel(shift: Shift) -> dict[str, Any]:
        shift_jobs = [j for j in jobs if j.shift_id == shift.pk]
        return {
            "shift": shift,
            "is_active_now": shift.pk in active_shift_ids,
            "personnel": personnel_map.get(shift.code, []),
            "jobs": shift_jobs,
            "total_jobs": len(shift_jobs),
            "status_counts": _status_counts(shift_jobs),
            "completion_pct": compute_completion_percent(shift_jobs),
            "carried_count": sum(1 for j in shift_jobs if j.carry_count > 0),
        }

    all_shift_panels = [_build_panel(shift) for shift in all_shifts]
    shift_panels = [panel for panel in all_shift_panels if panel["is_active_now"]]

    return {
        "now": now,
        "op_date": op_date,
        "all_shifts": all_shifts,
        "current_shifts": current_shifts,
        "selected_shift": selected_shift,
        "jobs": jobs,
        "shift_panels": shift_panels,
        "all_shift_panels": all_shift_panels,
        "status_counts": counts,
        "total_jobs": len(jobs),
        "done_count": counts.get(Job.Status.SELESAI, 0),
        "in_progress_count": counts.get(Job.Status.SEDANG, 0),
        "pending_count": counts.get(Job.Status.PENDING, 0),
        "pending_backlog_count": Job.objects.filter(status=Job.Status.PENDING).count(),
        "batal_count": counts.get(Job.Status.BATAL, 0),
        "belum_count": counts.get(Job.Status.BELUM, 0),
        "carried_count": sum(1 for j in jobs if j.carry_count > 0),
        "completion_pct": compute_completion_percent(jobs),
        "readiness_pct": _readiness_percent(jobs),
    }
