"""Roster forms with server-side validation (FR-RO-01..04)."""
from django import forms
from django.utils.translation import gettext_lazy as _

from apps.master.models import Personnel

from .models import RosterEntry


class RosterCellForm(forms.Form):
    """Single cell update payload with optional optimistic-lock version."""

    personnel_id = forms.IntegerField(min_value=1)
    date = forms.DateField()
    shift = forms.ChoiceField(choices=RosterEntry.ShiftCode.choices)
    version = forms.IntegerField(min_value=0, required=False)
    force = forms.BooleanField(required=False)


class RosterBulkFillForm(forms.Form):
    """Bulk fill shift across multiple personnel and a date range."""

    personnel_ids = forms.ModelMultipleChoiceField(
        queryset=Personnel.objects.filter(is_active=True).order_by("name", "code"),
        error_messages={"required": _("Select at least one personnel.")},
    )
    start_date = forms.DateField()
    end_date = forms.DateField()
    shift = forms.ChoiceField(choices=RosterEntry.ShiftCode.choices)

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get("start_date")
        end = cleaned.get("end_date")
        if start and end and end < start:
            self.add_error("end_date", _("End date must be on or after start date."))
        return cleaned


class CopyPreviousWeekForm(forms.Form):
    """Copy previous week's roster into the target week."""

    week_start = forms.DateField()
    overwrite = forms.BooleanField(required=False)


class ShiftAssignForm(forms.Form):
    """Add an active personnel to a shift on a given date."""

    date = forms.DateField()
    shift = forms.ChoiceField(
        choices=[
            (RosterEntry.ShiftCode.S1, "S1"),
            (RosterEntry.ShiftCode.S2, "S2"),
            (RosterEntry.ShiftCode.S3, "S3"),
        ]
    )
    personnel_id = forms.IntegerField(min_value=1)


class ShiftRemoveForm(forms.Form):
    """Remove a personnel from their shift (set OFF)."""

    date = forms.DateField()
    personnel_id = forms.IntegerField(min_value=1)


class ShiftReplaceForm(forms.Form):
    """Replace a personnel on a shift with another active personnel."""

    date = forms.DateField()
    shift = forms.ChoiceField(
        choices=[
            (RosterEntry.ShiftCode.S1, "S1"),
            (RosterEntry.ShiftCode.S2, "S2"),
            (RosterEntry.ShiftCode.S3, "S3"),
        ]
    )
    old_personnel_id = forms.IntegerField(min_value=1)
    new_personnel_id = forms.IntegerField(min_value=1)

    def clean(self):
        cleaned = super().clean()
        old_id = cleaned.get("old_personnel_id")
        new_id = cleaned.get("new_personnel_id")
        if old_id and new_id and old_id == new_id:
            self.add_error("new_personnel_id", _("Choose a different personnel to replace with."))
        return cleaned
