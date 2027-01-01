"""Master data services (FR-MD-01, BR-12)."""
from django.db import transaction

from apps.audit.models import AuditLog
from apps.audit.services import record

from .models import (
    Equipment,
    FunctionalLocation,
    JobTemplate,
    Material,
    Personnel,
    Shift,
    Team,
    Tool,
)

PERSONNEL_FIELDS = ("code", "name", "type", "position", "phone", "team", "is_active")
SNAPSHOT_FIELDS = ("code", "name", "type", "position", "phone", "team_id", "is_active")
FLOC_FIELDS = ("code", "name", "parent", "is_active")
FLOC_SNAPSHOT_FIELDS = ("code", "name", "parent_id", "is_active")
EQUIPMENT_FIELDS = ("code", "name", "category", "default_location", "is_active")
EQUIPMENT_SNAPSHOT_FIELDS = (
    "code",
    "name",
    "category",
    "default_location_id",
    "is_active",
)
MATERIAL_FIELDS = ("code", "name", "unit", "is_active")
TOOL_FIELDS = ("code", "name", "unit", "is_active")
JOB_TEMPLATE_FIELDS = (
    "code",
    "name",
    "description",
    "default_equipment",
    "default_location",
    "is_active",
)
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


def _team_snapshot(team: Team) -> dict:
    member_ids = sorted(team.members.values_list("pk", flat=True))
    return {
        "code": team.code,
        "name": team.name,
        "description": team.description,
        "is_active": team.is_active,
        "member_ids": member_ids,
    }


def _sync_team_members(team: Team, members) -> None:
    if members is None:
        return
    selected_ids = {p.pk for p in members}
    # Clear removed members from this team without deleting personnel.
    Personnel.objects.filter(team=team).exclude(pk__in=selected_ids).update(team=None)
    if selected_ids:
        # Enforce 1 personnel = 1 primary team by moving selected rows to this team.
        Personnel.objects.filter(pk__in=selected_ids).update(team=team)


@transaction.atomic
def create_team(*, form, actor=None, request=None) -> Team:
    """Create a team and optionally assign its initial members (audited)."""
    team = form.save()
    _sync_team_members(team, form.cleaned_data.get("members"))
    record(
        actor,
        AuditLog.Action.CREATE,
        "Team",
        team.pk,
        after=_team_snapshot(team),
        request=request,
    )
    return team


@transaction.atomic
def update_team(*, team: Team, form, actor=None, request=None) -> Team:
    """Update a team and synchronize its members (audited)."""
    before = _team_snapshot(team)
    updated = form.save()
    _sync_team_members(updated, form.cleaned_data.get("members"))
    record(
        actor,
        AuditLog.Action.UPDATE,
        "Team",
        updated.pk,
        before=before,
        after=_team_snapshot(updated),
        request=request,
    )
    return updated


@transaction.atomic
def set_team_active(*, team: Team, is_active: bool, actor=None, request=None) -> Team:
    """Soft-deactivate or reactivate a team (audited)."""
    before = _team_snapshot(team)
    team.is_active = is_active
    team.save(update_fields=["is_active", "updated_at"])
    record(
        actor,
        AuditLog.Action.UPDATE,
        "Team",
        team.pk,
        before=before,
        after=_team_snapshot(team),
        request=request,
    )
    return team


def _floc_snapshot(floc: FunctionalLocation) -> dict:
    return {field: getattr(floc, field) for field in FLOC_SNAPSHOT_FIELDS}


def _equipment_snapshot(equipment: Equipment) -> dict:
    return {field: getattr(equipment, field) for field in EQUIPMENT_SNAPSHOT_FIELDS}


def _material_snapshot(material: Material) -> dict:
    return {field: getattr(material, field) for field in MATERIAL_FIELDS}


def _tool_snapshot(tool: Tool) -> dict:
    return {field: getattr(tool, field) for field in TOOL_FIELDS}


def _job_template_snapshot(template: JobTemplate) -> dict:
    materials = [
        {"material_id": item.material_id, "qty": str(item.qty)}
        for item in template.material_items.select_related("material").order_by("material__code")
    ]
    tools = [
        {"tool_id": item.tool_id, "qty": str(item.qty)}
        for item in template.tool_items.select_related("tool").order_by("tool__code")
    ]
    return {
        "code": template.code,
        "name": template.name,
        "description": template.description,
        "default_equipment_id": template.default_equipment_id,
        "default_location_id": template.default_location_id,
        "is_active": template.is_active,
        "materials": materials,
        "tools": tools,
    }


@transaction.atomic
def create_job_template(
    *,
    form,
    material_formset=None,
    tool_formset=None,
    actor=None,
    request=None,
) -> JobTemplate:
    """Create a job template with optional default material/tool checklists."""
    template = form.save()
    if material_formset is not None:
        material_formset.instance = template
        material_formset.save()
    if tool_formset is not None:
        tool_formset.instance = template
        tool_formset.save()
    record(
        actor,
        AuditLog.Action.CREATE,
        "JobTemplate",
        template.pk,
        after=_job_template_snapshot(template),
        request=request,
    )
    return template


@transaction.atomic
def update_job_template(
    template: JobTemplate,
    *,
    form,
    material_formset=None,
    tool_formset=None,
    actor=None,
    request=None,
) -> JobTemplate:
    """Update a job template and its default checklists with audit logging."""
    before = _job_template_snapshot(JobTemplate.objects.get(pk=template.pk))
    template = form.save()
    if material_formset is not None:
        material_formset.save()
    if tool_formset is not None:
        tool_formset.save()
    record(
        actor,
        AuditLog.Action.UPDATE,
        "JobTemplate",
        template.pk,
        before=before,
        after=_job_template_snapshot(template),
        request=request,
    )
    return template


@transaction.atomic
def set_job_template_active(
    template: JobTemplate, is_active: bool, *, actor=None, request=None
) -> JobTemplate:
    """Activate or deactivate a job template and write an audit entry."""
    before = {"is_active": JobTemplate.objects.get(pk=template.pk).is_active}
    template.is_active = is_active
    template.save(update_fields=["is_active", "updated_at"])
    record(
        actor,
        AuditLog.Action.UPDATE,
        "JobTemplate",
        template.pk,
        before=before,
        after={"is_active": template.is_active},
        request=request,
    )
    return template


@transaction.atomic
def create_tool(*, data: dict, actor=None, request=None) -> Tool:
    """Create a tool record and write an audit entry."""
    tool = Tool.objects.create(**{field: data[field] for field in TOOL_FIELDS})
    record(
        actor,
        AuditLog.Action.CREATE,
        "Tool",
        tool.pk,
        after=_tool_snapshot(tool),
        request=request,
    )
    return tool


@transaction.atomic
def update_tool(tool: Tool, *, data: dict, actor=None, request=None) -> Tool:
    """Update a tool record and write before/after audit values."""
    original = Tool.objects.get(pk=tool.pk)
    before = _tool_snapshot(original)
    for field in TOOL_FIELDS:
        setattr(tool, field, data[field])
    tool.save()
    record(
        actor,
        AuditLog.Action.UPDATE,
        "Tool",
        tool.pk,
        before=before,
        after=_tool_snapshot(tool),
        request=request,
    )
    return tool


@transaction.atomic
def set_tool_active(
    tool: Tool, is_active: bool, *, actor=None, request=None
) -> Tool:
    """Activate or deactivate a tool record and write an audit entry."""
    before = {"is_active": Tool.objects.get(pk=tool.pk).is_active}
    tool.is_active = is_active
    tool.save(update_fields=["is_active", "updated_at"])
    record(
        actor,
        AuditLog.Action.UPDATE,
        "Tool",
        tool.pk,
        before=before,
        after={"is_active": tool.is_active},
        request=request,
    )
    return tool


@transaction.atomic
def create_material(*, data: dict, actor=None, request=None) -> Material:
    """Create a material record and write an audit entry."""
    material = Material.objects.create(**{field: data[field] for field in MATERIAL_FIELDS})
    record(
        actor,
        AuditLog.Action.CREATE,
        "Material",
        material.pk,
        after=_material_snapshot(material),
        request=request,
    )
    return material


@transaction.atomic
def update_material(
    material: Material, *, data: dict, actor=None, request=None
) -> Material:
    """Update a material record and write before/after audit values."""
    original = Material.objects.get(pk=material.pk)
    before = _material_snapshot(original)
    for field in MATERIAL_FIELDS:
        setattr(material, field, data[field])
    material.save()
    record(
        actor,
        AuditLog.Action.UPDATE,
        "Material",
        material.pk,
        before=before,
        after=_material_snapshot(material),
        request=request,
    )
    return material


@transaction.atomic
def set_material_active(
    material: Material, is_active: bool, *, actor=None, request=None
) -> Material:
    """Activate or deactivate a material record and write an audit entry."""
    before = {"is_active": Material.objects.get(pk=material.pk).is_active}
    material.is_active = is_active
    material.save(update_fields=["is_active", "updated_at"])
    record(
        actor,
        AuditLog.Action.UPDATE,
        "Material",
        material.pk,
        before=before,
        after={"is_active": material.is_active},
        request=request,
    )
    return material


@transaction.atomic
def create_equipment(*, data: dict, actor=None, request=None) -> Equipment:
    """Create an equipment record and write an audit entry."""
    equipment = Equipment.objects.create(**{field: data[field] for field in EQUIPMENT_FIELDS})
    record(
        actor,
        AuditLog.Action.CREATE,
        "Equipment",
        equipment.pk,
        after=_equipment_snapshot(equipment),
        request=request,
    )
    return equipment


@transaction.atomic
def update_equipment(
    equipment: Equipment, *, data: dict, actor=None, request=None
) -> Equipment:
    """Update an equipment record and write before/after audit values."""
    original = Equipment.objects.get(pk=equipment.pk)
    before = _equipment_snapshot(original)
    for field in EQUIPMENT_FIELDS:
        setattr(equipment, field, data[field])
    equipment.save()
    record(
        actor,
        AuditLog.Action.UPDATE,
        "Equipment",
        equipment.pk,
        before=before,
        after=_equipment_snapshot(equipment),
        request=request,
    )
    return equipment


@transaction.atomic
def set_equipment_active(
    equipment: Equipment, is_active: bool, *, actor=None, request=None
) -> Equipment:
    """Activate or deactivate an equipment record and write an audit entry."""
    before = {"is_active": Equipment.objects.get(pk=equipment.pk).is_active}
    equipment.is_active = is_active
    equipment.save(update_fields=["is_active", "updated_at"])
    record(
        actor,
        AuditLog.Action.UPDATE,
        "Equipment",
        equipment.pk,
        before=before,
        after={"is_active": equipment.is_active},
        request=request,
    )
    return equipment


@transaction.atomic
def create_personnel(*, data: dict, actor=None, request=None) -> Personnel:
    """Create a person and write an audit entry."""
    personnel = Personnel.objects.create(**{field: data.get(field) for field in PERSONNEL_FIELDS})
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
    for field in PERSONNEL_FIELDS:
        if field in data:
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
def create_functional_location(
    *, data: dict, actor=None, request=None
) -> FunctionalLocation:
    """Create a functional location and write an audit entry."""
    floc = FunctionalLocation.objects.create(**{field: data[field] for field in FLOC_FIELDS})
    record(
        actor,
        AuditLog.Action.CREATE,
        "FunctionalLocation",
        floc.pk,
        after=_floc_snapshot(floc),
        request=request,
    )
    return floc


@transaction.atomic
def update_functional_location(
    floc: FunctionalLocation, *, data: dict, actor=None, request=None
) -> FunctionalLocation:
    """Update a functional location and write before/after audit values."""
    original = FunctionalLocation.objects.get(pk=floc.pk)
    before = _floc_snapshot(original)
    for field in FLOC_FIELDS:
        setattr(floc, field, data[field])
    floc.save()
    record(
        actor,
        AuditLog.Action.UPDATE,
        "FunctionalLocation",
        floc.pk,
        before=before,
        after=_floc_snapshot(floc),
        request=request,
    )
    return floc


@transaction.atomic
def set_functional_location_active(
    floc: FunctionalLocation, is_active: bool, *, actor=None, request=None
) -> FunctionalLocation:
    """Activate or deactivate a functional location and write an audit entry."""
    before = {"is_active": FunctionalLocation.objects.get(pk=floc.pk).is_active}
    floc.is_active = is_active
    floc.save(update_fields=["is_active", "updated_at"])
    record(
        actor,
        AuditLog.Action.UPDATE,
        "FunctionalLocation",
        floc.pk,
        before=before,
        after={"is_active": floc.is_active},
        request=request,
    )
    return floc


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
