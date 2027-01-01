"""Roster Excel template, atomic import, and safe export (FR-RO-05, Appendix A)."""
from datetime import date, datetime, timedelta
from io import BytesIO
from typing import Any

from django.utils.translation import gettext as _
from openpyxl import Workbook

from apps.importer.models import ImportBatch
from apps.importer.services import (
    generate_template_workbook,
    record_import_batch,
    run_atomic_import,
    sanitize_excel_cell,
)
from apps.importer.specs import (
    ColumnSpec,
    ImportErrorItem,
    ImportResult,
    SheetSpec,
    TemplateSpec,
)
from apps.master.models import Personnel

from .models import RosterEntry
from .services import set_roster_cell, week_dates, week_start_for

DAY_COLUMNS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
SHIFT_CHOICES = ("S1", "S2", "S3", "OH", "OFF")

ROSTER_TEMPLATE_SPEC = TemplateSpec(
    key="roster",
    title="Roster (Weekly)",
    version="v1",
    sheets=(
        SheetSpec(
            name="roster",
            columns=(
                ColumnSpec(
                    name="personnel_code",
                    required=True,
                    example="P001",
                    description="Active personnel code from Master Data.",
                ),
                ColumnSpec(
                    name="week_start",
                    required=True,
                    example="2027-01-11",
                    description="Monday of the target week (YYYY-MM-DD).",
                ),
                ColumnSpec("mon", required=True, choices=SHIFT_CHOICES, example="S1"),
                ColumnSpec("tue", required=True, choices=SHIFT_CHOICES, example="S1"),
                ColumnSpec("wed", required=True, choices=SHIFT_CHOICES, example="S2"),
                ColumnSpec("thu", required=True, choices=SHIFT_CHOICES, example="S2"),
                ColumnSpec("fri", required=True, choices=SHIFT_CHOICES, example="S3"),
                ColumnSpec("sat", required=True, choices=SHIFT_CHOICES, example="OFF"),
                ColumnSpec("sun", required=True, choices=SHIFT_CHOICES, example="OFF"),
            ),
        ),
    ),
)


def _parse_excel_date(raw: Any) -> date | None:
    if isinstance(raw, datetime):
        return raw.date()
    if isinstance(raw, date):
        return raw
    if raw is None:
        return None
    text = str(raw).strip()
    if not text:
        return None
    try:
        return date.fromisoformat(text)
    except ValueError:
        return None


def _row_number(row_data: dict[str, Any], fallback: int) -> int:
    return int(row_data.get("_row", fallback))


def _validate_roster_rows(parsed: dict[str, list[dict[str, Any]]]) -> list[ImportErrorItem]:
    rows = parsed.get("roster", [])
    errors: list[ImportErrorItem] = []

    personnel_map = {
        p.code: p for p in Personnel.objects.only("id", "code", "is_active")
    }
    seen_keys: set[tuple[str, date]] = set()

    for idx, row in enumerate(rows, start=2):
        row_num = _row_number(row, idx)
        code = str(row.get("personnel_code") or "").strip()
        person = personnel_map.get(code)
        if person is None:
            errors.append(
                ImportErrorItem(
                    sheet="roster",
                    row=row_num,
                    column="personnel_code",
                    value=code,
                    reason=str(_("Unknown personnel code.")),
                )
            )
        elif not person.is_active:
            errors.append(
                ImportErrorItem(
                    sheet="roster",
                    row=row_num,
                    column="personnel_code",
                    value=code,
                    reason=str(_("Personnel is inactive.")),
                )
            )

        raw_week = row.get("week_start")
        parsed_week = _parse_excel_date(raw_week)
        if parsed_week is None:
            errors.append(
                ImportErrorItem(
                    sheet="roster",
                    row=row_num,
                    column="week_start",
                    value=raw_week,
                    reason=str(_("Invalid date. Use YYYY-MM-DD format.")),
                )
            )
        elif parsed_week.weekday() != 0:
            errors.append(
                ImportErrorItem(
                    sheet="roster",
                    row=row_num,
                    column="week_start",
                    value=parsed_week.isoformat(),
                    reason=str(_("week_start must be a Monday.")),
                )
            )
        elif code:
            key = (code, parsed_week)
            if key in seen_keys:
                errors.append(
                    ImportErrorItem(
                        sheet="roster",
                        row=row_num,
                        column="week_start",
                        value=f"{code} / {parsed_week.isoformat()}",
                        reason=str(_("Duplicate personnel_code and week_start in file.")),
                    )
                )
            seen_keys.add(key)

        for day_col in DAY_COLUMNS:
            val = str(row.get(day_col) or "").strip().upper()
            if val not in SHIFT_CHOICES:
                errors.append(
                    ImportErrorItem(
                        sheet="roster",
                        row=row_num,
                        column=day_col,
                        value=val,
                        reason=str(_("Shift must be one of: S1, S2, S3, OH, OFF.")),
                    )
                )

    return errors


def _commit_roster_rows(
    parsed: dict[str, list[dict[str, Any]]],
    actor,
    request=None,
) -> dict[str, int]:
    rows = parsed.get("roster", [])
    personnel_map = {
        p.code: p for p in Personnel.objects.filter(is_active=True)
    }
    created = 0
    updated = 0
    for row in rows:
        person = personnel_map[str(row["personnel_code"]).strip()]
        monday = _parse_excel_date(row["week_start"])
        assert monday is not None
        for offset, day_col in enumerate(DAY_COLUMNS):
            target_date = monday + timedelta(days=offset)
            shift_code = str(row[day_col]).strip().upper()
            entry, was_created = set_roster_cell(
                person,
                target_date,
                shift_code,
                actor,
                force=True,
                request=request,
            )
            if was_created:
                created += 1
            elif entry.version > 1:
                updated += 1
    return {"roster_rows": len(rows), "created_cells": created, "updated_cells": updated}


def generate_roster_template() -> BytesIO:
    """Generate the standard v1 roster Excel template workbook."""
    return generate_template_workbook(ROSTER_TEMPLATE_SPEC)


def import_roster_xlsx(
    file_obj,
    actor,
    request=None,
) -> tuple[ImportResult, ImportBatch]:
    """Validate and atomically import a weekly roster Excel file (FR-RO-05)."""
    result = run_atomic_import(
        file_obj,
        ROSTER_TEMPLATE_SPEC,
        validate_fn=_validate_roster_rows,
        commit_fn=lambda parsed: _commit_roster_rows(parsed, actor, request=request),
    )
    filename = getattr(file_obj, "name", "roster.xlsx")
    batch = record_import_batch(
        result=result,
        filename=filename,
        actor=actor,
        request=request,
    )
    return result, batch


def export_roster_xlsx(week_start: date) -> BytesIO:
    """Export one week's roster (Mon-Sun) matching v1 template with formula sanitization."""
    monday = week_start_for(week_start)
    dates = week_dates(monday)
    sunday = dates[-1]

    people = list(Personnel.objects.filter(is_active=True).order_by("code"))
    entries = {
        (e.personnel_id, e.date): e.shift
        for e in RosterEntry.objects.filter(
            personnel__in=people,
            date__range=(monday, sunday),
        ).only("personnel_id", "date", "shift")
    }

    wb = Workbook()
    ws = wb.active
    ws.title = "roster"
    ws.append(["personnel_code", "week_start", *DAY_COLUMNS])

    for person in people:
        row = [
            sanitize_excel_cell(person.code),
            monday.isoformat(),
            *[entries.get((person.pk, day), RosterEntry.ShiftCode.OFF) for day in dates],
        ]
        ws.append(row)

    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output
