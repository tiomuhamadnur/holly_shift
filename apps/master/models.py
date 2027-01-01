"""Master data models. Personnel is introduced early because User links to it."""
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _


class Team(models.Model):
    """A crew/squad template for fast shift roster assignment."""

    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name", "code"]
        verbose_name_plural = "teams"

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"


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
    team = models.ForeignKey(
        Team,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="members",
    )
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


class FunctionalLocation(models.Model):
    """A functional location, optionally nested under a parent (FR-MD-04, OI-09)."""

    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=150)
    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="children",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["code"]
        verbose_name_plural = "functional locations"

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"

    def clean(self):
        super().clean()
        if self.parent_id is None:
            return
        if self.pk and self.parent_id == self.pk:
            raise ValidationError({"parent": _("A functional location cannot be its own parent.")})

        seen = set()
        ancestor = self.parent
        while ancestor is not None:
            if ancestor.pk == self.pk:
                raise ValidationError({"parent": _("Parent would create a cycle.")})
            if ancestor.pk in seen:
                break
            seen.add(ancestor.pk)
            ancestor = ancestor.parent


class Equipment(models.Model):
    """An equipment asset with optional category and default location (FR-MD-03)."""

    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=150)
    category = models.CharField(max_length=100, blank=True)
    default_location = models.ForeignKey(
        FunctionalLocation,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="equipment",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["code"]
        verbose_name_plural = "equipment"

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"


class Material(models.Model):
    """A consumable material used in daily jobs (FR-MD-05)."""

    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=150)
    unit = models.CharField(max_length=30)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["code"]
        verbose_name_plural = "materials"

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"


class Tool(models.Model):
    """A reusable tool checked for readiness in daily jobs (FR-MD-06)."""

    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=150)
    unit = models.CharField(max_length=30)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["code"]
        verbose_name_plural = "tools"

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"


class JobTemplate(models.Model):
    """Reusable job template with optional defaults and checklists (FR-MD-07)."""

    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    default_equipment = models.ForeignKey(
        Equipment,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="job_templates",
    )
    default_location = models.ForeignKey(
        FunctionalLocation,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="job_templates",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["code"]
        verbose_name_plural = "job templates"

    def __str__(self) -> str:
        return f"{self.code} - {self.name}"


class JobTemplateMaterial(models.Model):
    """Default material item and quantity for a job template (FR-MD-07)."""

    template = models.ForeignKey(
        JobTemplate,
        on_delete=models.CASCADE,
        related_name="material_items",
    )
    material = models.ForeignKey(
        Material,
        on_delete=models.PROTECT,
        related_name="job_template_items",
    )
    qty = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )

    class Meta:
        ordering = ["material__code"]
        constraints = [
            models.UniqueConstraint(
                fields=["template", "material"],
                name="uniq_job_template_material",
            )
        ]

    def __str__(self) -> str:
        return f"{self.template.code} - {self.material.code} ({self.qty})"


class JobTemplateTool(models.Model):
    """Default tool item and quantity for a job template (FR-MD-07)."""

    template = models.ForeignKey(
        JobTemplate,
        on_delete=models.CASCADE,
        related_name="tool_items",
    )
    tool = models.ForeignKey(
        Tool,
        on_delete=models.PROTECT,
        related_name="job_template_items",
    )
    qty = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )

    class Meta:
        ordering = ["tool__code"]
        constraints = [
            models.UniqueConstraint(
                fields=["template", "tool"],
                name="uniq_job_template_tool",
            )
        ]

    def __str__(self) -> str:
        return f"{self.template.code} - {self.tool.code} ({self.qty})"
