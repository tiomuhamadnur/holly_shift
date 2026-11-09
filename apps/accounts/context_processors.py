"""Template helpers shared by every page."""
from django.http import HttpRequest


def permission_codes(request: HttpRequest) -> dict[str, frozenset[str]]:
    """Expose the signed-in user's permission codes to templates."""
    user = getattr(request, "user", None)
    if user is None or not user.is_authenticated:
        return {"user_permission_codes": frozenset()}
    return {"user_permission_codes": frozenset(user.permission_codes)}
