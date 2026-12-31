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

from .services import DASHBOARD_CHANNEL, _redis_client, dashboard_snapshot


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
