"""Master data models. Personnel is introduced early because User links to it."""
from django.core.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext_lazy as _


class Personnel(models.Model):
    """A staff member (organic or outsourced/TAD). Full CRUD arrives in P2."""

    class Type(models.TextChoices):
        ORGANIK = "ORGANIK", _("Organik")
        TAD = "TAD", _("TAD")

    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=150)
    type = models.CharField(max_length=10, choices=Type.choices, default=Type.ORGANIK)
    position = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=30, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "personnel"

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"


class Shift(models.Model):
    """An operating shift; times are editable, codes stay stable (BR-02)."""

    code = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100)
    start_time = models.TimeField()
    end_time = models.TimeField()
    spans_midnight = models.BooleanField(default=False)
    order = models.PositiveSmallIntegerField(unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order"]
        verbose_name_plural = "shifts"

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"

    def clean(self):
        super().clean()
        if self.start_time is None or self.end_time is None:
            return
        if self.spans_midnight and self.end_time >= self.start_time:
            raise ValidationError(
                {"end_time": _("A shift spanning midnight must end before it starts.")}
            )
        if not self.spans_midnight and self.end_time <= self.start_time:
            raise ValidationError(
                {"end_time": _("A shift must end after it starts unless it spans midnight.")}
            )
