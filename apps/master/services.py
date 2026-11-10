"""Master data services (FR-MD-01, BR-12)."""
from django.db import transaction

from apps.audit.models import AuditLog
from apps.audit.services import record

from .models import Personnel


@transaction.atomic
def set_personnel_active(
    personnel: Personnel, is_active: bool, *, actor=None, request=None
) -> Personnel:
    """Activate or deactivate a person and write an audit entry."""
    before = {"is_active": personnel.is_active}
    personnel.is_active = is_active
    personnel.save(update_fields=["is_active", "updated_at"])
    record(
        actor,
        AuditLog.Action.UPDATE,
        "Personnel",
        personnel.pk,
        before=before,
        after={"is_active": personnel.is_active},
        request=request,
    )
    return personnel
