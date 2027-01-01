"""Dashboard views (FR-DB-01..06)."""
from __future__ import annotations

import time
from datetime import date

from django.http import HttpRequest, HttpResponse, JsonResponse, StreamingHttpResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.http import require_GET

from apps.accounts.permissions import permission_required
from apps.core.models import SystemSetting
from apps.core.time import operational_date
from apps.jobs.models import Job

from .services import DASHBOARD_CHANNEL, _redis_client, dashboard_snapshot

DISPLAY_STATUS_COLUMNS = (
    (Job.Status.BELUM, "Not Started", "status-belum"),
    (Job.Status.SEDANG, "In Progress", "status-sedang"),
    (Job.Status.SELESAI, "Completed", "status-selesai"),
    (Job.Status.PENDING, "Pending", "status-pending"),
    (Job.Status.BATAL, "Cancelled", "status-batal"),
)


def _display_context(now=None) -> dict:
    """Build read-only room display context with minimal data (FR-DB-01, BR-15)."""
    now = now or timezone.now()
    snapshot = dashboard_snapshot(now=now)
    jobs_by_status: dict[str, list[Job]] = {code: [] for code, _, _ in DISPLAY_STATUS_COLUMNS}
    for job in snapshot["jobs"]:
        jobs_by_status.setdefault(job.status, []).append(job)
    status_columns = [
        {
            "code": code,
            "label": label,
            "css_class": css_class,
            "jobs": jobs_by_status.get(code, []),
            "count": len(jobs_by_status.get(code, [])),
        }
        for code, label, css_class in DISPLAY_STATUS_COLUMNS
    ]
    completion = snapshot["completion_pct"]
    ring_circumference = 2 * 3.14159265 * 44
    ring_offset = (
        round(ring_circumference * (1 - completion / 100), 2)
        if completion is not None
        else round(ring_circumference, 2)
    )
    settings_obj = SystemSetting.load()
    return {
        **snapshot,
        "status_columns": status_columns,
        "ring_circumference": round(ring_circumference, 2),
        "ring_offset": ring_offset,
        "refresh_seconds": settings_obj.dashboard_refresh_seconds,
        "display_theme": (
            "holly-light"
            if settings_obj.display_mode == SystemSetting.DisplayMode.LIGHT
            else "holly"
        ),
        "page_title": "Room Display",
    }


def _parse_date(raw: str | None) -> date | None:
    if not raw:
        return None
    try:
        return date.fromisoformat(raw.strip())
    except ValueError:
        return None


@permission_required("dashboard.monitor")
@require_GET
def supervisor_dashboard(request: HttpRequest) -> HttpResponse:
    """Supervisor dashboard (FR-DB-05)."""
    op_date = _parse_date(request.GET.get("date")) or operational_date(timezone.now())
    shift_code = (request.GET.get("shift") or "").strip().upper() or None
    snapshot = dashboard_snapshot(target_date=op_date, shift_code=shift_code)
    settings_obj = SystemSetting.load()
    context = {
        **snapshot,
        "refresh_seconds": settings_obj.dashboard_refresh_seconds,
        "page_title": "Dashboard",
    }
    return render(request, "dashboard/supervisor.html", context)


@permission_required("dashboard.monitor")
@require_GET
def dashboard_partial(request: HttpRequest) -> HttpResponse:
    """HTMX partial refresh for supervisor dashboard (FR-DB-02 fallback)."""
    op_date = _parse_date(request.GET.get("date")) or operational_date(timezone.now())
    shift_code = (request.GET.get("shift") or "").strip().upper() or None
    snapshot = dashboard_snapshot(target_date=op_date, shift_code=shift_code)
    return render(request, "dashboard/_supervisor_body.html", snapshot)


@permission_required("dashboard.monitor")
@require_GET
def dashboard_summary_api(request: HttpRequest) -> JsonResponse:
    """JSON summary for lightweight polling/monitoring."""
    op_date = _parse_date(request.GET.get("date")) or operational_date(timezone.now())
    shift_code = (request.GET.get("shift") or "").strip().upper() or None
    snap = dashboard_snapshot(target_date=op_date, shift_code=shift_code)
    return JsonResponse(
        {
            "op_date": snap["op_date"].isoformat(),
            "shift": snap["selected_shift"].code if snap["selected_shift"] else None,
            "current_shifts": [s.code for s in snap["current_shifts"]],
            "total_jobs": snap["total_jobs"],
            "status_counts": snap["status_counts"],
            "completion_pct": snap["completion_pct"],
            "readiness_pct": snap["readiness_pct"],
            "carried_count": snap["carried_count"],
            "updated_at": timezone.localtime().isoformat(),
        }
    )


@permission_required("dashboard.monitor")
@require_GET
def dashboard_stream(request: HttpRequest) -> StreamingHttpResponse:
    """SSE stream backed by Redis Pub/Sub (FR-DB-02)."""
    client = _redis_client()

    def event_stream():
        # Initial comment to open the stream quickly.
        yield ": connected\n\n"
        if client is None:
            # Fallback: periodic heartbeat; client will use polling endpoint.
            while True:
                yield "event: heartbeat\ndata: {}\n\n"
                time.sleep(15)
            return
        pubsub = client.pubsub()
        pubsub.subscribe(DASHBOARD_CHANNEL)
        try:
            last_heartbeat = time.monotonic()
            while True:
                message = pubsub.get_message(ignore_subscribe_messages=True, timeout=1.0)
                if message and message.get("type") == "message":
                    data = message.get("data")
                    if isinstance(data, bytes):
                        data = data.decode("utf-8", errors="ignore")
                    yield f"event: dashboard\ndata: {data}\n\n"
                now_mono = time.monotonic()
                if now_mono - last_heartbeat >= 15:
                    yield "event: heartbeat\ndata: {}\n\n"
                    last_heartbeat = now_mono
        finally:
            try:
                pubsub.close()
            except Exception:
                pass

    response = StreamingHttpResponse(event_stream(), content_type="text/event-stream")
    response["Cache-Control"] = "no-cache"
    response["X-Accel-Buffering"] = "no"
    return response


@permission_required("dashboard.monitor")
@require_GET
def room_display(request: HttpRequest) -> HttpResponse:
    """Room display 1920x1080 read-only view (FR-DB-01, BR-15)."""
    return render(request, "dashboard/display.html", _display_context())


@permission_required("dashboard.monitor")
@require_GET
def room_display_partial(request: HttpRequest) -> HttpResponse:
    """HTMX partial refresh for room display (FR-DB-01, FR-DB-02)."""
    return render(request, "dashboard/_display_body.html", _display_context())
