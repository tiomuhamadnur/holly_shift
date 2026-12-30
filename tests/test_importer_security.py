"""Tests for import limits, file type enforcement and formula safety (P2-T12)."""
from io import BytesIO

import pytest
from openpyxl import Workbook, load_workbook

from apps.core.models import SystemSetting
from apps.importer.services import (
    generate_template_workbook,
    parse_and_validate_workbook,
    run_atomic_import,
    sanitize_excel_cell,
)
from apps.importer.specs import ColumnSpec, SheetSpec, TemplateSpec

SPEC = TemplateSpec(
    key="tool",
    title="Tool Master",
    version="v1",
    sheets=(
        SheetSpec(
            name="tool",
            columns=(
                ColumnSpec(name="code", required=True, example="TL-1"),
                ColumnSpec(name="name", required=True, example="Wrench"),
            ),
        ),
    ),
)


@pytest.mark.parametrize("ext", [".csv", ".xls", ".xlsm", ".txt"])
def test_rejects_disallowed_file_extensions(ext):
    buf = BytesIO(b"dummy")
    buf.name = f"upload{ext}"

    _parsed, errors = parse_and_validate_workbook(buf, SPEC)

    assert len(errors) == 1
    assert errors[0].column == "file"


def test_rejects_corrupt_xlsx_payload():
    buf = BytesIO(b"not a real zip workbook")
    buf.name = "broken.xlsx"

    _parsed, errors = parse_and_validate_workbook(buf, SPEC)

    assert len(errors) == 1
    assert errors[0].column == "file"


@pytest.mark.django_db
def test_run_atomic_import_reads_row_limit_from_system_setting():
    setting = SystemSetting.load()
    setting.max_import_rows = 2
    setting.save()

    buf = generate_template_workbook(SPEC)
    wb = load_workbook(buf)
    ws = wb["tool"]
    ws.append(["TL-2", "Hammer"])
    ws.append(["TL-3", "Pliers"])
    out = BytesIO()
    wb.save(out)
    out.name = "tools.xlsx"
    out.seek(0)

    result = run_atomic_import(out, SPEC)

    assert result.ok is False
    assert any(err.column == "row" for err in result.errors)


def test_formulas_are_not_evaluated_during_import():
    wb = Workbook()
    meta = wb.active
    meta.title = "Petunjuk"
    meta["B2"] = "v1"
    ws = wb.create_sheet("tool")
    ws.append(["code*", "name*"])
    ws.append(["TL-1", "=1+1"])
    out = BytesIO()
    wb.save(out)
    out.name = "formula.xlsx"
    out.seek(0)

    parsed, errors = parse_and_validate_workbook(out, SPEC)

    # openpyxl data_only=True returns None for uncached formulas, so required check rejects it.
    assert parsed["tool"][0]["name"] is None
    assert len(errors) == 1
    assert errors[0].column == "name"


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("=1+1", "'=1+1"),
        ("+SUM(A1)", "'+SUM(A1)"),
        ("-10", "'-10"),
        ("@cmd", "'@cmd"),
        ("\t=1+1", "'\t=1+1"),
        ("\r+cmd", "'\r+cmd"),
        ("safe text", "safe text"),
        (123, 123),
        (None, None),
    ],
)
def test_sanitize_excel_cell_all_prefixes(raw, expected):
    assert sanitize_excel_cell(raw) == expected
