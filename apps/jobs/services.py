"""Job services: creation, updates, status machine, checklists, attachments (FR-JOB-01..09)."""
import base64
from datetime import date, timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count, Q
from django.utils import timezone
from django.utils.translation import gettext as _

from apps.audit.services import record
from apps.core.images import compress_image
from apps.master.models import JobTemplate, Material, Personnel, Shift, Team, Tool
from apps.roster.models import RosterEntry
from apps.roster.services import week_dates, week_start_for

from .models import Attachment, Job, JobAssignee, JobMaterial, JobStatusEvent, JobTool

MAX_PHOTOS_PER_EVENT = 3
ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    Job.Status.BELUM: {
        Job.Status.SEDANG,
        Job.Status.SELESAI,
        Job.Status.PENDING,
        Job.Status.BATAL,
    },
    Job.Status.SEDANG: {
        Job.Status.SELESAI,
        Job.Status.PENDING,
        Job.Status.BATAL,
    },
    Job.Status.PENDING: {
        Job.Status.BELUM,
        Job.Status.BATAL,
    },
    Job.Status.SELESAI: {
        Job.Status.SEDANG,
    },
    Job.Status.BATAL: {
        Job.Status.BELUM,
    },
}
REASON_REQUIRED_TARGETS = {Job.Status.PENDING, Job.Status.BATAL}
REOPEN_PAIRS = {
    (Job.Status.SELESAI, Job.Status.SEDANG),
    (Job.Status.BATAL, Job.Status.BELUM),
}


class JobConflictError(Exception):
    """Raised when a job update carries a stale optimistic-lock version (BR-09)."""

    def __init__(self, current: Job):
        self.current = current
        super().__init__(_("This job was updated by another user. Please refresh and try again."))


def _snapshot(job: Job) -> dict:
    return {
        "number": job.number,
        "title": job.title,
        "work_date": job.work_date.isoformat(),
        "shift": job.shift.code,
        "status": job.status,
        "equipment_id": job.equipment_id,
        "functional_location_id": job.functional_location_id,
        "version": job.version,
        "carry_count": job.carry_count,
    }


def _actor_or_none(actor):
    return actor if getattr(actor, "is_authenticated", False) else None


def generate_job_number(work_date: date) -> str:
    """Generate sequential job number ``JOB-YYYYMMDD-NNN`` for ``work_date``."""
    prefix = f"JOB-{work_date.strftime('%Y%m%d')}-"
    last_number = (
        Job.objects.filter(number__startswith=prefix)
        .order_by("-number")
        .values_list("number", flat=True)
        .first()
    )
    seq = 1
    if last_number:
        try:
            seq = int(last_number.rsplit("-", 1)[-1]) + 1
        except ValueError:
            seq = Job.objects.filter(number__startswith=prefix).count() + 1
    return f"{prefix}{seq:03d}"


def find_off_roster_personnel(
    personnel_list: list[Personnel],
    work_date: date,
    shift_code: str,
) -> list[Personnel]:
    """Return assigned personnel not rostered on ``(work_date, shift_code)`` (BR-10)."""
    if not personnel_list:
        return []
    scheduled_ids = set(
        RosterEntry.objects.filter(
            personnel__in=personnel_list,
            date=work_date,
            shift=shift_code,
        ).values_list("personnel_id", flat=True)
    )
    return [person for person in personnel_list if person.pk not in scheduled_ids]


def get_on_roster_personnel(work_date: date, shift: Shift) -> list[Personnel]:
    """Return active personnel rostered on ``(work_date, shift)`` ordered by name."""
    entries = (
        RosterEntry.objects.filter(
            date=work_date,
            shift=shift.code,
            personnel__is_active=True,
        )
        .select_related("personnel", "personnel__team")
        .order_by("personnel__name", "personnel__code")
    )
    return [entry.personnel for entry in entries]


def get_active_teams_with_counts() -> list[Team]:
    """Return active teams annotated with their active member count."""
    return list(
        Team.objects.filter(is_active=True)
        .annotate(member_count=Count("members", filter=Q(members__is_active=True)))
        .filter(member_count__gt=0)
        .order_by("name", "code")
    )


def _copy_template_checklists(job: Job, template: JobTemplate) -> None:
    mat_items = [
        JobMaterial(job=job, material=item.material, qty=item.qty)
        for item in template.material_items.select_related("material").all()
    ]
    tool_items = [
        JobTool(job=job, tool=item.tool, qty=item.qty)
        for item in template.tool_items.select_related("tool").all()
    ]
    if mat_items:
        JobMaterial.objects.bulk_create(mat_items)
    if tool_items:
        JobTool.objects.bulk_create(tool_items)


@transaction.atomic
def create_job(
    *,
    title: str,
    work_date: date,
    shift: Shift,
    assignees: list[Personnel],
    actor,
    description: str = "",
    template: JobTemplate | None = None,
    equipment=None,
    functional_location=None,
    request=None,
) -> tuple[Job, list[Personnel]]:
    """Create a job with auto number, assignees, template checklists, and audit."""
    if not assignees:
        raise ValidationError(_("Assign at least one personnel."))

    if template is not None:
        if equipment is None:
            equipment = template.default_equipment
        if functional_location is None:
            functional_location = template.default_location

    user = _actor_or_none(actor)
    job = Job.objects.create(
        number=generate_job_number(work_date),
        title=title.strip(),
        description=description.strip(),
        template=template,
        equipment=equipment,
        functional_location=functional_location,
        work_date=work_date,
        shift=shift,
        status=Job.Status.BELUM,
        created_by=user,
        updated_by=user,
    )
    JobAssignee.objects.bulk_create(
        [JobAssignee(job=job, personnel=person) for person in assignees]
    )
    if template is not None:
        _copy_template_checklists(job, template)

    JobStatusEvent.objects.create(
        job=job,
        from_status="",
        to_status=Job.Status.BELUM,
        reason="",
        changed_by=user,
    )
    record(actor, "job.create", "Job", job.pk, None, _snapshot(job), request)
    off_roster = find_off_roster_personnel(assignees, work_date, shift.code)
    from apps.dashboard.services import publish_dashboard_event

    publish_dashboard_event("job.created", {"job_id": job.pk, "work_date": str(work_date)})
    return job, off_roster


@transaction.atomic
def update_job(
    job: Job,
    *,
    title: str,
    work_date: date,
    shift: Shift,
    assignees: list[Personnel],
    actor,
    description: str = "",
    equipment=None,
    functional_location=None,
    expected_version: int | None = None,
    request=None,
) -> tuple[Job, list[Personnel]]:
    """Update job metadata and assignees with optimistic lock and audit."""
    locked = Job.objects.select_for_update().select_related("shift").get(pk=job.pk)
    if expected_version is not None and locked.version != expected_version:
        raise JobConflictError(locked)
    if not assignees:
        raise ValidationError(_("Assign at least one personnel."))

    before = _snapshot(locked)
    locked.title = title.strip()
    locked.description = description.strip()
    locked.work_date = work_date
    locked.shift = shift
    locked.equipment = equipment
    locked.functional_location = functional_location
    locked.version += 1
    locked.updated_by = _actor_or_none(actor)
    locked.save()

    locked.assignees.all().delete()
    JobAssignee.objects.bulk_create(
        [JobAssignee(job=locked, personnel=person) for person in assignees]
    )
    record(actor, "job.update", "Job", locked.pk, before, _snapshot(locked), request)
    off_roster = find_off_roster_personnel(assignees, work_date, shift.code)
    return locked, off_roster


def _save_attachments(job: Job, event: JobStatusEvent, photos: list, actor) -> None:
    if len(photos) > MAX_PHOTOS_PER_EVENT:
        raise ValidationError(
            _("A maximum of %(max)d photos can be attached per status update.")
            % {"max": MAX_PHOTOS_PER_EVENT}
        )
    user = _actor_or_none(actor)
    records = []
    for upload in photos:
        compressed = compress_image(
            upload,
            max_side=1280,
            quality=70,
            max_bytes=300 * 1024,
        )
        raw = compressed.read()
        records.append(
            Attachment(
                job=job,
                status_event=event,
                filename=getattr(upload, "name", "photo.jpg")[:255],
                content_type="image/jpeg",
                size_bytes=len(raw),
                payload_b64=base64.b64encode(raw).decode("ascii"),
                uploaded_by=user,
            )
        )
    if records:
        Attachment.objects.bulk_create(records)


def required_permission_for_transition(from_status: str, to_status: str) -> str:
    """Return the permission codename required for a status transition."""
    if (from_status, to_status) in REOPEN_PAIRS:
        return "job.reopen"
    if to_status in REASON_REQUIRED_TARGETS:
        return "job.cancel_pending"
    return "job.status_update"


@transaction.atomic
def transition_job_status(
    job: Job,
    to_status: str,
    actor,
    *,
    reason: str = "",
    photos: list | None = None,
    request=None,
) -> JobStatusEvent:
    """Execute a validated status transition with reason, auto timestamps, photos, audit."""
    locked = Job.objects.select_for_update().select_related("shift").get(pk=job.pk)
    from_status = locked.status
    target = (to_status or "").strip().upper()
    if target not in ALLOWED_TRANSITIONS.get(from_status, set()):
        raise ValidationError(
            _("Cannot transition job from %(from)s to %(to)s.")
            % {"from": from_status, "to": target}
        )

    clean_reason = (reason or "").strip()
    is_reopen = (from_status, target) in REOPEN_PAIRS
    if (target in REASON_REQUIRED_TARGETS or is_reopen) and not clean_reason:
        raise ValidationError(_("A reason is required for this status change."))

    before = _snapshot(locked)
    now = timezone.now()
    locked.status = target
    if target == Job.Status.SEDANG:
        if locked.started_at is None:
            locked.started_at = now
        if is_reopen:
            locked.finished_at = None
    elif target == Job.Status.SELESAI:
        if locked.started_at is None:
            locked.started_at = now
        locked.finished_at = now

    locked.version += 1
    locked.updated_by = _actor_or_none(actor)
    locked.save()

    event = JobStatusEvent.objects.create(
        job=locked,
        from_status=from_status,
        to_status=target,
        reason=clean_reason,
        changed_by=_actor_or_none(actor),
    )
    if photos:
        _save_attachments(locked, event, list(photos), actor)

    record(actor, "job.status", "Job", locked.pk, before, _snapshot(locked), request)
    from apps.dashboard.services import publish_dashboard_event

    publish_dashboard_event("job.status", {"job_id": locked.pk, "status": locked.status})
    return event


@transaction.atomic
def toggle_material_ready(
    item: JobMaterial,
    actor,
    *,
    is_ready: bool | None = None,
    request=None,
) -> JobMaterial:
    """Toggle a job material checklist item Siap/Belum and audit it."""
    before = {"material_id": item.material_id, "is_ready": item.is_ready}
    new_state = (not item.is_ready) if is_ready is None else bool(is_ready)
    item.is_ready = new_state
    item.ready_by = _actor_or_none(actor) if new_state else None
    item.ready_at = timezone.now() if new_state else None
    item.save(update_fields=["is_ready", "ready_by", "ready_at"])
    record(
        actor,
        "job.checklist",
        "JobMaterial",
        item.pk,
        before,
        {"material_id": item.material_id, "is_ready": item.is_ready},
        request,
    )
    return item


@transaction.atomic
def toggle_tool_ready(
    item: JobTool,
    actor,
    *,
    is_ready: bool | None = None,
    request=None,
) -> JobTool:
    """Toggle a job tool checklist item Siap/Belum and audit it."""
    before = {"tool_id": item.tool_id, "is_ready": item.is_ready}
    new_state = (not item.is_ready) if is_ready is None else bool(is_ready)
    item.is_ready = new_state
    item.ready_by = _actor_or_none(actor) if new_state else None
    item.ready_at = timezone.now() if new_state else None
    item.save(update_fields=["is_ready", "ready_by", "ready_at"])
    record(
        actor,
        "job.checklist",
        "JobTool",
        item.pk,
        before,
        {"tool_id": item.tool_id, "is_ready": item.is_ready},
        request,
    )
    return item


@transaction.atomic
def add_job_material(
    job: Job,
    material: Material,
    qty: Decimal,
    actor,
    request=None,
) -> JobMaterial:
    """Add or update a material checklist row on a job."""
    item, _created = JobMaterial.objects.update_or_create(
        job=job,
        material=material,
        defaults={"qty": qty},
    )
    record(
        actor,
        "job.checklist_add",
        "JobMaterial",
        item.pk,
        None,
        {"job_id": job.pk, "material_id": material.pk, "qty": str(qty)},
        request,
    )
    return item


@transaction.atomic
def add_job_tool(job: Job, tool: Tool, qty: Decimal, actor, request=None) -> JobTool:
    """Add or update a tool checklist row on a job."""
    item, _created = JobTool.objects.update_or_create(
        job=job,
        tool=tool,
        defaults={"qty": qty},
    )
    record(
        actor,
        "job.checklist_add",
        "JobTool",
        item.pk,
        None,
        {"job_id": job.pk, "tool_id": tool.pk, "qty": str(qty)},
        request,
    )
    return item


def compute_readiness_percent(job: Job) -> int | None:
    """Return checklist readiness percent (Siap / total), or None if no checklist items."""
    mats = list(job.material_items.all())
    tools = list(job.tool_items.all())
    total = len(mats) + len(tools)
    if total == 0:
        return None
    ready = sum(1 for item in mats if item.is_ready) + sum(1 for item in tools if item.is_ready)
    return round(ready / total * 100)


def get_planning_data(target_date: date, mode: str = "day") -> dict:
    """Build daily per-shift or weekly planning view data without loading photos."""
    shifts = list(Shift.objects.filter(is_active=True).order_by("order"))
    monday = week_start_for(target_date)
    dates = week_dates(monday)
    sunday = dates[-1]

    if mode == "week":
        jobs = list(
            Job.objects.filter(work_date__range=(monday, sunday))
            .select_related("shift", "equipment", "functional_location")
            .prefetch_related("assignees__personnel", "material_items", "tool_items")
            .order_by("work_date", "shift__order", "number")
        )
        grid = {(day, s.pk): [] for day in dates for s in shifts}
        for job in jobs:
            job.readiness_pct = compute_readiness_percent(job)
            grid.setdefault((job.work_date, job.shift_id), []).append(job)
        week_rows = [
            {
                "shift": shift,
                "cells": [{"date": day, "jobs": grid.get((day, shift.pk), [])} for day in dates],
            }
            for shift in shifts
        ]
        return {
            "mode": "week",
            "target_date": target_date,
            "week_start": monday,
            "week_end": sunday,
            "prev_week": monday - timedelta(days=7),
            "next_week": monday + timedelta(days=7),
            "dates": dates,
            "shifts": shifts,
            "week_rows": week_rows,
        }

    jobs = list(
        Job.objects.filter(work_date=target_date)
        .select_related("shift", "equipment", "functional_location")
        .prefetch_related("assignees__personnel", "material_items", "tool_items")
        .order_by("shift__order", "number")
    )
    by_shift = {shift.pk: [] for shift in shifts}
    for job in jobs:
        job.readiness_pct = compute_readiness_percent(job)
        by_shift.setdefault(job.shift_id, []).append(job)

    panels = [{"shift": shift, "jobs": by_shift.get(shift.pk, [])} for shift in shifts]
    return {
        "mode": "day",
        "target_date": target_date,
        "prev_date": target_date - timedelta(days=1),
        "next_date": target_date + timedelta(days=1),
        "week_start": monday,
        "panels": panels,
    }

