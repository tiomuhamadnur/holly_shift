"""Health, operational overview home, and development-only design catalog."""
from django.conf import settings
from django.http import Http404, HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render

from apps.dashboard.services import dashboard_snapshot
from apps.master.models import Personnel


def health(request: HttpRequest) -> JsonResponse:
    """Lightweight liveness probe used by Docker and monitoring."""
    return JsonResponse({"status": "ok"})


def home(request: HttpRequest) -> HttpResponse:
    """Operational overview landing page after sign-in."""
    if not request.user.is_authenticated:
        return render(request, "core/home.html")

    snapshot = dashboard_snapshot()
    context = {
        "op_date": snapshot["op_date"],
        "current_shifts": snapshot["current_shifts"],
        "today_jobs": snapshot["jobs"],
        "total_today": snapshot["total_jobs"],
        "done_count": snapshot["done_count"],
        "in_progress_count": snapshot["in_progress_count"],
        "carried_count": snapshot["carried_count"],
        "pending_count": snapshot["pending_backlog_count"],
        "completion_pct": snapshot["completion_pct"],
        "readiness_pct": snapshot["readiness_pct"],
        "active_personnel_count": Personnel.objects.filter(is_active=True).count(),
    }
    return render(request, "core/home.html", context)


def ui_catalog(request: HttpRequest) -> HttpResponse:
    """Render the component catalog. Available only while DEBUG is on."""
    if not settings.DEBUG:
        raise Http404
    return render(request, "dev/ui.html")
