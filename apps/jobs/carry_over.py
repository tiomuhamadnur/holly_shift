"""Carry-over, handover notes, Pending backlog, search, and KPI helpers (BR-03, -04, -08)."""
from datetime import date, datetime

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from django.utils.translation import gettext as _

from apps.audit.services import record
from apps.core.time import next_shift_slot, operational_date, to_jakarta
from apps.master.models import Shift

from .models import Job, JobCarryOver, JobStatusEvent

CARRY_OVER_STATUSES = (Job.Status.BELUM, Job.Status.SEDANG)


def _job_slot_snapshot(job: Job) -> dict:
    return {
        "number": job.number,
        "work_date": job.work_date.isoformat(),
        "shift": job.shift.code,
        "status": job.status,
        "carry_count": job.carry_count,
        "version": job.version,
    }


def resolve_ending_shift(now: datetime | None = None) -> tuple[date, Shift]:
    """Identify the shift that just ended at ``now`` in Asia/Jakarta."""
    current = to_jakarta(now or timezone.now())
    shifts = list(Shift.objects.filter(is_active=True).order_by("order"))
    if not shifts:
        raise ValueError("No active shifts configured.")

    current_hm = (current.hour, current.minute)
    best = min(
        shifts,
        key=lambda s: (
            (current_hm[0] * 60 + current_hm[1])
            - (s.end_time.hour * 60 + s.end_time.minute)
        )
        % (24 * 60),
    )
    op_date = operational_date(current, shifts)
    if best.spans_midnight and current.time() < shifts[0].start_time:
        # Still inside the night shift before Shift 1; operational_date handles it
        pass
    elif best.spans_midnight and current.hour == best.end_time.hour:
        # e.g. 07:00 WIB -> S3 that just ended belonged to yesterday's operational day
        from datetime import timedelta

        op_date = current.date() - timedelta(days=1)
    return op_date, best


@transaction.atomic
def run_carry_over(
    from_date: date,
    from_shift: Shift,
    *,
    actor=None,
    dry_run: bool = False,
    request=None,
) -> dict[str, int]:
    """Move Belum/Sedang jobs from ``(from_date, from_shift)`` to the next shift idempotently."""
    shifts = list(Shift.objects.filter(is_active=True).order_by("order"))
    to_date, to_shift = next_shift_slot(from_date, from_shift, shifts)

    candidates = list(
        Job.objects.select_for_update()
        .select_related("shift")
        .filter(
            work_date=from_date,
            shift=from_shift,
            status__in=CARRY_OVER_STATUSES,
        )
        .order_by("number")
    )
    already_moved = set(
        JobCarryOver.objects.filter(
            job__in=candidates,
            from_date=from_date,
            from_shift=from_shift,
        ).values_list("job_id", flat=True)
    )

    stats = {"moved": 0, "skipped": 0, "would_move": 0}
    for job in candidates:
        if job.pk in already_moved:
            stats["skipped"] += 1
            continue
        if dry_run:
            stats["would_move"] += 1
            continue

        before = _job_slot_snapshot(job)
        job.work_date = to_date
        job.shift = to_shift
        job.carry_count += 1
        job.version += 1
        job.save(update_fields=["work_date", "shift", "carry_count", "version", "updated_at"])

        auto_note = str(
            _(
                "Carried over automatically from %(from_date)s %(from_shift)s "
                "to %(to_date)s %(to_shift)s (status: %(status)s)."
            )
            % {
                "from_date": from_date.isoformat(),
                "from_shift": from_shift.code,
                "to_date": to_date.isoformat(),
                "to_shift": to_shift.code,
                "status": job.status,
            }
        )
        JobCarryOver.objects.create(
            job=job,
            from_date=from_date,
            from_shift=from_shift,
            to_date=to_date,
            to_shift=to_shift,
            auto_note=auto_note,
        )
        record(actor, "job.carry_over", "Job", job.pk, before, _job_slot_snapshot(job), request)
        stats["moved"] += 1

    return stats


@transaction.atomic
def update_handover_note(
    carry_over: JobCarryOver,
    manual_note: str,
    actor,
    request=None,
) -> JobCarryOver:
    """Update the optional manual handover note on a carry-over record (BR-04)."""
    before = {"manual_note": carry_over.manual_note}
    carry_over.manual_note = (manual_note or "").strip()
    carry_over.save(update_fields=["manual_note"])
    record(
        actor,
        "job.handover_note",
        "JobCarryOver",
        carry_over.pk,
        before,
        {"manual_note": carry_over.manual_note},
        request,
    )
    return carry_over


@transaction.atomic
def reactivate_pending_job(
    job: Job,
    target_date: date,
    target_shift: Shift,
    actor,
    *,
    note: str = "",
    request=None,
) -> Job:
    """Reactivate a Pending job onto a chosen operational date and shift (FR-JOB-08)."""
    locked = Job.objects.select_for_update().select_related("shift").get(pk=job.pk)
    if locked.status != Job.Status.PENDING:
        raise ValidationError(_("Only Pending jobs can be reactivated."))

    before = _job_slot_snapshot(locked)
    locked.status = Job.Status.BELUM
    locked.work_date = target_date
    locked.shift = target_shift
    locked.version += 1
    locked.updated_by = actor if getattr(actor, "is_authenticated", False) else None
    locked.save()

    clean_note = (note or "").strip() or str(
        _("Reactivated to %(date)s %(shift)s.")
        % {"date": target_date.isoformat(), "shift": target_shift.code}
    )
    JobStatusEvent.objects.create(
        job=locked,
        from_status=Job.Status.PENDING,
        to_status=Job.Status.BELUM,
        reason=clean_note,
        changed_by=actor if getattr(actor, "is_authenticated", False) else None,
    )
    record(actor, "job.reactivate", "Job", locked.pk, before, _job_slot_snapshot(locked), request)
    from apps.dashboard.services import publish_dashboard_event

    publish_dashboard_event("job.reactivated", {"job_id": locked.pk})
    return locked


def filter_jobs_queryset(params: dict):
    """Return the filtered job queryset for list and DataTables views."""

    qs = (
        Job.objects.select_related("shift", "equipment", "functional_location")
        .prefetch_related("assignees__personnel")
        .order_by("-work_date", "shift__order", "number")
    )
    q = (params.get("q") or "").strip()
    if q:
        qs = qs.filter(Q(number__icontains=q) | Q(title__icontains=q) | Q(description__icontains=q))
    if params.get("date"):
        try:
            qs = qs.filter(work_date=date.fromisoformat(str(params["date"]).strip()))
        except ValueError:
            pass
    if params.get("shift"):
        qs = qs.filter(shift__code=params["shift"].strip().upper())
    if params.get("status"):
        qs = qs.filter(status=params["status"].strip().upper())
    if params.get("equipment"):
        qs = qs.filter(equipment_id=params["equipment"])
    if params.get("floc"):
        qs = qs.filter(functional_location_id=params["floc"])
    if params.get("personnel"):
        qs = qs.filter(assignees__personnel_id=params["personnel"]).distinct()
    return qs


def search_jobs(params: dict) -> list[Job]:
    """Filter jobs by query, date range, shift, status, equipment, floc, or personnel."""
    return list(filter_jobs_queryset(params))


def compute_completion_percent(jobs: list[Job]) -> float | None:
    """Compute Selesai / (all scheduled - Batal) as a percentage (Pending included)."""
    denominator = sum(1 for job in jobs if job.status != Job.Status.BATAL)
    if denominator == 0:
        return None
    done = sum(1 for job in jobs if job.status == Job.Status.SELESAI)
    return round(done / denominator * 100, 1)
