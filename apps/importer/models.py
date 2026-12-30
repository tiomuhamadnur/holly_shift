"""Import history models (FR-IMP-07)."""
from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from .specs import ImportErrorItem


class ImportBatch(models.Model):
    """Stores metadata and validation errors for every import attempt (FR-IMP-07)."""

    class Status(models.TextChoices):
        SUCCESS = "SUCCESS", _("Success")
        FAILED = "FAILED", _("Failed")

    template_key = models.CharField(max_length=50, db_index=True)
    template_version = models.CharField(max_length=20)
    filename = models.CharField(max_length=255)
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.FAILED,
        db_index=True,
    )
    row_counts = models.JSONField(default=dict, blank=True)
    total_rows = models.PositiveIntegerField(default=0)
    error_count = models.PositiveIntegerField(default=0)
    errors_json = models.JSONField(default=list, blank=True)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="import_batches",
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("import batch")
        verbose_name_plural = _("import batches")

    def __str__(self) -> str:
        return f"{self.template_key} ({self.filename}) - {self.status}"

    def error_items(self) -> list[ImportErrorItem]:
        """Rehydrate stored error dicts into ImportErrorItem dataclasses."""
        return [
            ImportErrorItem(
                sheet=item.get("sheet", ""),
                row=int(item.get("row", 0)),
                column=item.get("column", ""),
                value=item.get("value", ""),
                reason=item.get("reason", ""),
            )
            for item in (self.errors_json or [])
        ]
