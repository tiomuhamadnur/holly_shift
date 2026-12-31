"""Job, checklist, status event, and attachment models (FR-JOB-01..09, BR-05, BR-14)."""
from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.master.models import (
    Equipment,
    FunctionalLocation,
    JobTemplate,
    Material,
    Personnel,
    Shift,
    Tool,
)


class Job(models.Model):
    """A scheduled operational job attached to a shift and operational day."""

    class Status(models.TextChoices):
        BELUM = "BELUM", _("Not Started")
        SEDANG = "SEDANG", _("In Progress")
        SELESAI = "SELESAI", _("Completed")
        PENDING = "PENDING", _("Pending")
        BATAL = "BATAL", _("Cancelled")

    number = models.CharField(max_length=25, unique=True)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    template = models.ForeignKey(
        JobTemplate,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="jobs",
    )
    equipment = models.ForeignKey(
        Equipment,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="jobs",
    )
    functional_location = models.ForeignKey(
        FunctionalLocation,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="jobs",
    )
    work_date = models.DateField()
    shift = models.ForeignKey(
        Shift,
        on_delete=models.PROTECT,
        related_name="jobs",
    )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.BELUM,
    )
    carry_count = models.PositiveIntegerField(default=0)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    version = models.PositiveIntegerField(default=1)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="jobs_created",
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="jobs_updated",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["work_date", "shift__order", "number"]
        indexes = [
            models.Index(fields=["work_date", "shift", "status"], name="idx_job_date_shift_status"),
            models.Index(fields=["status", "work_date"], name="idx_job_status_date"),
        ]

    def __str__(self) -> str:
        return f"{self.number} - {self.title}"


class JobAssignee(models.Model):
    """A personnel assigned to a job (FR-JOB-01)."""

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="assignees")
    personnel = models.ForeignKey(
        Personnel,
        on_delete=models.PROTECT,
        related_name="job_assignments",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["job", "personnel"],
                name="unique_job_assignee",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.job.number} -> {self.personnel.code}"


class JobMaterial(models.Model):
    """Dynamic material readiness checklist item for a job (FR-JOB-02)."""

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="material_items")
    material = models.ForeignKey(
        Material,
        on_delete=models.PROTECT,
        related_name="job_items",
    )
    qty = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    is_ready = models.BooleanField(default=False)
    ready_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="materials_marked_ready",
    )
    ready_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["material__code"]
        constraints = [
            models.UniqueConstraint(
                fields=["job", "material"],
                name="unique_job_material",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.job.number}: {self.material.code} x {self.qty}"


class JobTool(models.Model):
    """Dynamic tool readiness checklist item for a job (FR-JOB-02)."""

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="tool_items")
    tool = models.ForeignKey(
        Tool,
        on_delete=models.PROTECT,
        related_name="job_items",
    )
    qty = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    is_ready = models.BooleanField(default=False)
    ready_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="tools_marked_ready",
    )
    ready_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["tool__code"]
        constraints = [
            models.UniqueConstraint(
                fields=["job", "tool"],
                name="unique_job_tool",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.job.number}: {self.tool.code} x {self.qty}"


class JobStatusEvent(models.Model):
    """Immutable history record of every job status transition (FR-JOB-05, -12)."""

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="status_events")
    from_status = models.CharField(max_length=10, blank=True)
    to_status = models.CharField(max_length=10, choices=Job.Status.choices)
    reason = models.TextField(blank=True)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="job_status_changes",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self) -> str:
        return f"{self.job.number}: {self.from_status or 'NEW'} -> {self.to_status}"


class Attachment(models.Model):
    """Compressed base64 image stored separately from Job list queries (BR-14)."""

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="attachments")
    status_event = models.ForeignKey(
        JobStatusEvent,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="attachments",
    )
    filename = models.CharField(max_length=255)
    content_type = models.CharField(max_length=50, default="image/jpeg")
    size_bytes = models.PositiveIntegerField(default=0)
    payload_b64 = models.TextField()
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="job_attachments",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]

    def __str__(self) -> str:
        return f"{self.job.number}: {self.filename} ({self.size_bytes} B)"


class JobCarryOver(models.Model):
    """Immutable carry-over record with optional manual handover note (BR-03, BR-04)."""

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="carry_overs")
    from_date = models.DateField()
    from_shift = models.ForeignKey(
        Shift,
        on_delete=models.PROTECT,
        related_name="carry_overs_out",
    )
    to_date = models.DateField()
    to_shift = models.ForeignKey(
        Shift,
        on_delete=models.PROTECT,
        related_name="carry_overs_in",
    )
    auto_note = models.TextField()
    manual_note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["job", "from_date", "from_shift"],
                name="unique_job_carry_over_from_slot",
            ),
        ]

    def __str__(self) -> str:
        return (
            f"{self.job.number}: {self.from_date} {self.from_shift.code}"
            f" -> {self.to_date} {self.to_shift.code}"
        )
