"""Health, operational overview home, and development-only design catalog."""
from django.conf import settings
from django.http import Http404, HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render
from django.utils import timezone

from apps.core.time import active_shifts, operational_date
from apps.jobs.carry_over import compute_completion_percent
from apps.jobs.models import Job
from apps.master.models import Personnel


def health(request: HttpRequest) -> JsonResponse:
    """Lightweight liveness probe used by Docker and monitoring."""
    return JsonResponse({"status": "ok"})


def home(request: HttpRequest) -> HttpResponse:
    """Operational overview landing page after sign-in."""
    if not request.user.is_authenticated:
        return render(request, "core/home.html")

    now = timezone.now()
    op_date = operational_date(now)
    current_shifts = active_shifts(now)

    today_jobs = list(
        Job.objects.filter(work_date=op_date)
        .select_related("shift", "equipment", "functional_location")
        .prefetch_related("assignees__personnel")
        .order_by("shift__order", "number")
    )
    pending_count = Job.objects.filter(status=Job.Status.PENDING).count()
    carried_count = sum(1 for j in today_jobs if j.carry_count > 0)
    in_progress_count = sum(1 for j in today_jobs if j.status == Job.Status.SEDANG)
    done_count = sum(1 for j in today_jobs if j.status == Job.Status.SELESAI)

    context = {
        "op_date": op_date,
        "current_shifts": current_shifts,
        "today_jobs": today_jobs,
        "total_today": len(today_jobs),
        "done_count": done_count,
        "in_progress_count": in_progress_count,
        "carried_count": carried_count,
        "pending_count": pending_count,
        "completion_pct": compute_completion_percent(today_jobs),
        "active_personnel_count": Personnel.objects.filter(is_active=True).count(),
    }
    return render(request, "core/home.html", context)


def ui_catalog(request: HttpRequest) -> HttpResponse:
    """Render the component catalog. Available only while DEBUG is on."""
    if not settings.DEBUG:
        raise Http404
    return render(request, "dev/ui.html")
