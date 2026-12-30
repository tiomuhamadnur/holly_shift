"""Excel template generation, validation, and atomic import engine (FR-IMP-01, -03)."""
from collections.abc import Callable
from io import BytesIO
from pathlib import Path
from typing import Any
from zipfile import BadZipFile

from django.db import transaction
from django.utils.translation import gettext as _
from openpyxl import Workbook, load_workbook
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

from apps.audit.models import AuditLog
from apps.audit.services import record as record_audit
from apps.core.models import SystemSetting

from .models import ImportBatch
from .specs import (
    DEFAULT_MAX_IMPORT_ERRORS,
    DEFAULT_MAX_IMPORT_ROWS,
    TEMPLATE_VERSION_LABEL_CELL,
    TEMPLATE_VERSION_SHEET,
    TEMPLATE_VERSION_VALUE_CELL,
    ImportErrorItem,
    ImportResult,
    SheetSpec,
    TemplateSpec,
)

FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")
DROPDOWN_MAX_ROW = 5000


def sanitize_excel_cell(value: Any) -> Any:
    """Prefix strings starting with formula triggers to prevent injection (FR-IMP-06)."""
    if isinstance(value, str) and value.startswith(FORMULA_PREFIXES):
        return f"'{value}"
    return value


def _normalize_header(raw: Any) -> str:
    if raw is None:
        return ""
    return str(raw).strip().rstrip("*").strip()


def _is_empty_row(values: tuple[Any, ...]) -> bool:
    return all(val is None or str(val).strip() == "" for val in values)


def _add_error(
    errors: list[ImportErrorItem],
    *,
    sheet: str,
    row: int,
    column: str,
    value: Any,
    reason: str,
    max_errors: int,
) -> bool:
    if len(errors) < max_errors:
        errors.append(
            ImportErrorItem(
                sheet=sheet,
                row=row,
                column=column,
                value=value,
                reason=reason,
            )
        )
    return len(errors) >= max_errors


def _populate_instructions_sheet(ws, spec: TemplateSpec) -> None:
    ws.title = TEMPLATE_VERSION_SHEET
    ws["A1"] = str(_("Import template"))
    ws["B1"] = spec.title
    ws[TEMPLATE_VERSION_LABEL_CELL] = "template_version"
    ws[TEMPLATE_VERSION_VALUE_CELL] = spec.version
    ws["A3"] = str(_("Instructions"))
    ws["B3"] = str(
        _(
            "Columns marked with * are required. Do not rename sheets or headers. "
            "One invalid row rejects the entire file."
        )
    )
    row_idx = 5
    ws.cell(row=row_idx, column=1, value=str(_("Sheet")))
    ws.cell(row=row_idx, column=2, value=str(_("Column")))
    ws.cell(row=row_idx, column=3, value=str(_("Required")))
    ws.cell(row=row_idx, column=4, value=str(_("Notes")))
    row_idx += 1
    for sheet in spec.sheets:
        for col in sheet.columns:
            ws.cell(row=row_idx, column=1, value=sheet.name)
            ws.cell(row=row_idx, column=2, value=col.header)
            ws.cell(row=row_idx, column=3, value=str(_("Yes") if col.required else _("No")))
            note = col.description
            if col.choices:
                allowed = ", ".join(col.choices)
                note = f"{note} ({allowed})".strip() if note else allowed
            ws.cell(row=row_idx, column=4, value=note)
            row_idx += 1


def generate_template_workbook(spec: TemplateSpec) -> BytesIO:
    """Generate a standard .xlsx import template with instructions and dropdowns."""
    wb = Workbook()
    _populate_instructions_sheet(wb.active, spec)

    for sheet_spec in spec.sheets:
        ws = wb.create_sheet(title=sheet_spec.name)
        for col_idx, col in enumerate(sheet_spec.columns, start=1):
            ws.cell(row=1, column=col_idx, value=col.header)
            ws.cell(row=2, column=col_idx, value=sanitize_excel_cell(col.example))
            if col.choices:
                col_letter = get_column_letter(col_idx)
                formula = '"' + ",".join(col.choices) + '"'
                validation = DataValidation(
                    type="list",
                    formula1=formula,
                    allow_blank=not col.required,
                )
                ws.add_data_validation(validation)
                validation.add(f"{col_letter}2:{col_letter}{DROPDOWN_MAX_ROW}")

    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output


def _measure_file_bytes(file_obj) -> int:
    size = getattr(file_obj, "size", None)
    if size is not None:
        return int(size)
    pos = file_obj.tell()
    file_obj.seek(0, 2)
    end = file_obj.tell()
    file_obj.seek(pos)
    return int(end)


def _check_file_envelope(
    file_obj, *, max_mb: int, errors: list[ImportErrorItem], max_errors: int
) -> bool:
    name = getattr(file_obj, "name", "")
    if name and Path(name).suffix.lower() != ".xlsx":
        _add_error(
            errors,
            sheet="-",
            row=0,
            column="file",
            value=name,
            reason=str(_("Only .xlsx files are supported.")),
            max_errors=max_errors,
        )
        return False

    size_bytes = _measure_file_bytes(file_obj)
    if size_bytes > max_mb * 1024 * 1024:
        _add_error(
            errors,
            sheet="-",
            row=0,
            column="file",
            value=f"{size_bytes} bytes",
            reason=str(_("File exceeds the maximum allowed size of %(mb)s MB.") % {"mb": max_mb}),
            max_errors=max_errors,
        )
        return False
    return True


def _check_template_version(
    wb, spec: TemplateSpec, errors: list[ImportErrorItem], max_errors: int
) -> bool:
    if TEMPLATE_VERSION_SHEET not in wb.sheetnames:
        _add_error(
            errors,
            sheet=TEMPLATE_VERSION_SHEET,
            row=0,
            column="sheet",
            value=TEMPLATE_VERSION_SHEET,
            reason=str(
                _("Missing instructions sheet '%(sheet)s'.")
                % {"sheet": TEMPLATE_VERSION_SHEET}
            ),
            max_errors=max_errors,
        )
        return False
    ws = wb[TEMPLATE_VERSION_SHEET]
    version = ws[TEMPLATE_VERSION_VALUE_CELL].value
    if str(version or "").strip() != spec.version:
        _add_error(
            errors,
            sheet=TEMPLATE_VERSION_SHEET,
            row=2,
            column="template_version",
            value=version,
            reason=str(
                _("Template version mismatch. Expected '%(expected)s'.")
                % {"expected": spec.version}
            ),
            max_errors=max_errors,
        )
        return False
    return True


def _parse_sheet(
    ws,
    sheet_spec: SheetSpec,
    *,
    remaining_rows: int,
    errors: list[ImportErrorItem],
    max_errors: int,
) -> list[dict[str, Any]]:
    rows_iter = ws.iter_rows(values_only=True)
    header_row = next(rows_iter, None)
    if not header_row:
        _add_error(
            errors,
            sheet=sheet_spec.name,
            row=1,
            column="header",
            value="",
            reason=str(_("Sheet is missing its header row.")),
            max_errors=max_errors,
        )
        return []

    header_index = {_normalize_header(val): idx for idx, val in enumerate(header_row)}
    missing_headers = [col.name for col in sheet_spec.columns if col.name not in header_index]
    if missing_headers:
        for col_name in missing_headers:
            if _add_error(
                errors,
                sheet=sheet_spec.name,
                row=1,
                column=col_name,
                value="",
                reason=str(_("Missing required header column.")),
                max_errors=max_errors,
            ):
                break
        return []

    parsed: list[dict[str, Any]] = []
    for row_num, values in enumerate(rows_iter, start=2):
        if _is_empty_row(values):
            continue
        if len(parsed) >= remaining_rows:
            _add_error(
                errors,
                sheet=sheet_spec.name,
                row=row_num,
                column="row",
                value=row_num,
                reason=str(_("File exceeds the maximum allowed row limit.")),
                max_errors=max_errors,
            )
            break

        record: dict[str, Any] = {"_row": row_num}
        for col in sheet_spec.columns:
            idx = header_index[col.name]
            raw_val = values[idx] if idx < len(values) else None
            val = raw_val.strip() if isinstance(raw_val, str) else raw_val
            record[col.name] = val
            is_blank = val is None or val == ""
            if col.required and is_blank:
                _add_error(
                    errors,
                    sheet=sheet_spec.name,
                    row=row_num,
                    column=col.name,
                    value=raw_val,
                    reason=str(_("This field is required.")),
                    max_errors=max_errors,
                )
            elif col.choices and not is_blank and str(val) not in col.choices:
                _add_error(
                    errors,
                    sheet=sheet_spec.name,
                    row=row_num,
                    column=col.name,
                    value=raw_val,
                    reason=str(
                        _("Invalid value. Allowed: %(choices)s.")
                        % {"choices": ", ".join(col.choices)}
                    ),
                    max_errors=max_errors,
                )
        parsed.append(record)
    return parsed


def parse_and_validate_workbook(
    file_obj,
    spec: TemplateSpec,
    *,
    max_mb: int = 5,
    max_rows: int = DEFAULT_MAX_IMPORT_ROWS,
    max_errors: int = DEFAULT_MAX_IMPORT_ERRORS,
    validate_fn: Callable[[dict[str, list[dict[str, Any]]]], list[ImportErrorItem]] | None = None,
) -> tuple[dict[str, list[dict[str, Any]]], list[ImportErrorItem]]:
    """Validate an uploaded .xlsx workbook against spec and collect all errors."""
    errors: list[ImportErrorItem] = []
    if not _check_file_envelope(file_obj, max_mb=max_mb, errors=errors, max_errors=max_errors):
        return {}, errors

    try:
        file_obj.seek(0)
        wb = load_workbook(file_obj, read_only=True, data_only=True)
    except (BadZipFile, OSError, ValueError):
        _add_error(
            errors,
            sheet="-",
            row=0,
            column="file",
            value=getattr(file_obj, "name", ""),
            reason=str(_("Could not read workbook. Ensure it is a valid .xlsx file.")),
            max_errors=max_errors,
        )
        return {}, errors

    try:
        if not _check_template_version(wb, spec, errors, max_errors):
            return {}, errors

        parsed: dict[str, list[dict[str, Any]]] = {}
        total_rows = 0
        for sheet_spec in spec.sheets:
            if sheet_spec.name not in wb.sheetnames:
                _add_error(
                    errors,
                    sheet=sheet_spec.name,
                    row=0,
                    column="sheet",
                    value=sheet_spec.name,
                    reason=str(
                        _("Missing required sheet '%(sheet)s'.")
                        % {"sheet": sheet_spec.name}
                    ),
                    max_errors=max_errors,
                )
                continue
            rows = _parse_sheet(
                wb[sheet_spec.name],
                sheet_spec,
                remaining_rows=max(0, max_rows - total_rows),
                errors=errors,
                max_errors=max_errors,
            )
            parsed[sheet_spec.name] = rows
            total_rows += len(rows)

        if validate_fn is not None and not errors:
            extra_errors = validate_fn(parsed)
            errors.extend(extra_errors[: max(0, max_errors - len(errors))])
        return parsed, errors
    finally:
        wb.close()


def run_atomic_import(
    file_obj,
    spec: TemplateSpec,
    *,
    validate_fn: Callable[[dict[str, list[dict[str, Any]]]], list[ImportErrorItem]] | None = None,
    commit_fn: Callable[[dict[str, list[dict[str, Any]]]], dict[str, int]] | None = None,
    max_mb: int | None = None,
    max_rows: int | None = None,
    max_errors: int = DEFAULT_MAX_IMPORT_ERRORS,
) -> ImportResult:
    """Validate the entire file first; commit inside transaction.atomic only if zero errors."""
    if max_mb is None or max_rows is None:
        settings_obj = SystemSetting.load()
        if max_mb is None:
            max_mb = settings_obj.max_import_mb
        if max_rows is None:
            max_rows = settings_obj.max_import_rows

    parsed, errors = parse_and_validate_workbook(
        file_obj,
        spec,
        max_mb=max_mb,
        max_rows=max_rows,
        max_errors=max_errors,
        validate_fn=validate_fn,
    )
    counts = {sheet: len(rows) for sheet, rows in parsed.items()}
    if errors:
        return ImportResult(
            ok=False,
            template_key=spec.key,
            template_version=spec.version,
            counts=counts,
            errors=errors,
            committed=False,
        )

    if commit_fn is not None:
        with transaction.atomic():
            committed_counts = commit_fn(parsed)
        if committed_counts is not None:
            counts = committed_counts

    return ImportResult(
        ok=True,
        template_key=spec.key,
        template_version=spec.version,
        counts=counts,
        errors=[],
        committed=commit_fn is not None,
    )


@transaction.atomic
def record_import_batch(
    *,
    result: ImportResult,
    filename: str,
    actor=None,
    request=None,
) -> ImportBatch:
    """Persist an ImportBatch history record and write an audit log entry (FR-IMP-07)."""
    status = ImportBatch.Status.SUCCESS if result.ok else ImportBatch.Status.FAILED
    batch = ImportBatch.objects.create(
        template_key=result.template_key,
        template_version=result.template_version,
        filename=filename,
        status=status,
        row_counts=result.counts,
        total_rows=result.total_rows,
        error_count=len(result.errors),
        errors_json=[err.as_dict() for err in result.errors],
        uploaded_by=actor if getattr(actor, "is_authenticated", False) else None,
    )
    record_audit(
        actor,
        AuditLog.Action.IMPORT,
        "ImportBatch",
        batch.pk,
        after={
            "template_key": batch.template_key,
            "template_version": batch.template_version,
            "filename": batch.filename,
            "status": batch.status,
            "total_rows": batch.total_rows,
            "error_count": batch.error_count,
        },
        request=request,
    )
    return batch
