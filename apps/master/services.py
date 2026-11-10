"""Master data services (FR-MD-01, BR-12)."""
from django.db import transaction

from apps.audit.models import AuditLog
from apps.audit.services import record

from .models import Personnel, Shift

SNAPSHOT_FIELDS = ("code", "name", "type", "position", "phone", "is_active")
SHIFT_SNAPSHOT_FIELDS = (
    "code",
    "name",
    "start_time",
    "end_time",
    "spans_midnight",
    "order",
    "is_active",
)


def _snapshot(personnel: Personnel) -> dict:
    return {field: getattr(personnel, field) for field in SNAPSHOT_FIELDS}


def _shift_snapshot(shift: Shift) -> dict:
    data = {field: getattr(shift, field) for field in SHIFT_SNAPSHOT_FIELDS}
    for field in ("start_time", "end_time"):
        if data[field] is not None:
            data[field] = data[field].isoformat()
    return data


@transaction.atomic
def create_personnel(*, data: dict, actor=None, request=None) -> Personnel:
    """Create a person and write an audit entry."""
    personnel = Personnel.objects.create(**{field: data[field] for field in SNAPSHOT_FIELDS})
    record(
        actor,
        AuditLog.Action.CREATE,
        "Personnel",
        personnel.pk,
        after=_snapshot(personnel),
        request=request,
    )
    return personnel


@transaction.atomic
def update_personnel(personnel: Personnel, *, data: dict, actor=None, request=None) -> Personnel:
    """Update a person and write before/after audit values."""
    original = Personnel.objects.get(pk=personnel.pk)
    before = _snapshot(original)
    for field in SNAPSHOT_FIELDS:
        setattr(personnel, field, data[field])
    personnel.save()
    record(
        actor,
        AuditLog.Action.UPDATE,
        "Personnel",
        personnel.pk,
        before=before,
        after=_snapshot(personnel),
        request=request,
    )
    return personnel


@transaction.atomic
def update_shift(shift: Shift, *, data: dict, actor=None, request=None) -> Shift:
    """Update a shift definition and write before/after audit values."""
    original = Shift.objects.get(pk=shift.pk)
    before = _shift_snapshot(original)
    for field in SHIFT_SNAPSHOT_FIELDS:
        setattr(shift, field, data[field])
    shift.save()
    record(
        actor,
        AuditLog.Action.UPDATE,
        "Shift",
        shift.pk,
        before=before,
        after=_shift_snapshot(shift),
        request=request,
    )
    return shift


@transaction.atomic
def set_personnel_active(
    personnel: Personnel, is_active: bool, *, actor=None, request=None
) -> Personnel:
    """Activate or deactivate a person and write an audit entry."""
    before = {"is_active": Personnel.objects.get(pk=personnel.pk).is_active}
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
