"""Template helpers shared by every page."""
from django.conf import settings
from django.http import HttpRequest


def permission_codes(request: HttpRequest) -> dict[str, object]:
    """Expose the signed-in user's permission codes and debug flag to templates."""
    user = getattr(request, "user", None)
    if user is None or not user.is_authenticated:
        return {"user_permission_codes": frozenset(), "debug": settings.DEBUG}
    return {
        "user_permission_codes": frozenset(user.permission_codes),
        "debug": settings.DEBUG,
    }
