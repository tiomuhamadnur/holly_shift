"""Roster data models (FR-RO-01, BR-09, BR-11)."""
from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

from apps.master.models import Personnel


class RosterEntry(models.Model):
    """One personnel's shift assignment on a single operational date."""

    class ShiftCode(models.TextChoices):
        S1 = "S1", _("S1")
        S2 = "S2", _("S2")
        S3 = "S3", _("S3")
        OH = "OH", _("OH")
        OFF = "OFF", _("OFF")

    personnel = models.ForeignKey(
        Personnel,
        on_delete=models.PROTECT,
        related_name="roster_entries",
    )
    date = models.DateField()
    shift = models.CharField(
        max_length=4,
        choices=ShiftCode.choices,
        default=ShiftCode.OFF,
    )
    version = models.PositiveIntegerField(default=1)
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="roster_updates",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["date", "personnel__name"]
        verbose_name_plural = "roster entries"
        constraints = [
            models.UniqueConstraint(
                fields=["personnel", "date"],
                name="unique_roster_personnel_date",
            ),
        ]
        indexes = [
            models.Index(fields=["date", "shift"], name="idx_roster_date_shift"),
            models.Index(fields=["personnel", "date"], name="idx_roster_personnel_date"),
        ]

    def __str__(self) -> str:
        return f"{self.personnel.code} @ {self.date.isoformat()} = {self.shift}"
