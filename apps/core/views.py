"""Health, landing, and development-only design catalog endpoints."""
from django.conf import settings
from django.http import Http404, HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render


def health(request: HttpRequest) -> JsonResponse:
    """Lightweight liveness probe used by Docker and monitoring."""
    return JsonResponse({"status": "ok"})


def home(request: HttpRequest) -> HttpResponse:
    """Landing page after sign-in; modules arrive in later phases."""
    return render(request, "core/home.html")


def ui_catalog(request: HttpRequest) -> HttpResponse:
    """Render the component catalog. Available only while DEBUG is on."""
    if not settings.DEBUG:
        raise Http404
    return render(request, "dev/ui.html")
