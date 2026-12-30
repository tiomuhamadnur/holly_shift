"""Tests for the Excel import framework (P2-T10, FR-IMP-01, -03)."""
from io import BytesIO

import pytest
from openpyxl import load_workbook

from apps.importer.services import (
    generate_template_workbook,
    parse_and_validate_workbook,
    run_atomic_import,
    sanitize_excel_cell,
)
from apps.importer.specs import ColumnSpec, ImportErrorItem, SheetSpec, TemplateSpec
from apps.master.models import Material

SAMPLE_SPEC = TemplateSpec(
    key="material",
    title="Material Master",
    version="v1",
    sheets=(
        SheetSpec(
            name="material",
            columns=(
                ColumnSpec(name="code", required=True, example="MAT-001"),
                ColumnSpec(name="name", required=True, example="Grease"),
                ColumnSpec(name="uom", required=True, example="kg"),
                ColumnSpec(
                    name="active",
                    required=True,
                    choices=("YES", "NO"),
                    example="YES",
                ),
            ),
        ),
    ),
)


def _make_xlsx(rows, *, version="v1", sheet_name="material", headers=None):
    buf = generate_template_workbook(SAMPLE_SPEC)
    wb = load_workbook(buf)
    wb["Petunjuk"]["B2"] = version
    ws = wb[sheet_name] if sheet_name in wb.sheetnames else wb.active
    if sheet_name not in wb.sheetnames:
        ws = wb["material"]
        ws.title = sheet_name
    ws.delete_rows(1, ws.max_row)
    if headers is None:
        headers = ["code*", "name*", "uom*", "active*"]
    ws.append(headers)
    for row in rows:
        ws.append(row)
    out = BytesIO()
    wb.save(out)
    out.name = "upload.xlsx"
    out.seek(0)
    return out


def test_generate_template_includes_instructions_version_and_dropdown():
    buf = generate_template_workbook(SAMPLE_SPEC)
    wb = load_workbook(buf)

    assert "Petunjuk" in wb.sheetnames
    assert wb["Petunjuk"]["B2"].value == "v1"
    ws = wb["material"]
    assert [cell.value for cell in ws[1]] == ["code*", "name*", "uom*", "active*"]
    assert [cell.value for cell in ws[2]] == ["MAT-001", "Grease", "kg", "YES"]
    assert len(ws.data_validations.dataValidation) == 1


def test_rejects_non_xlsx_extension():
    buf = BytesIO(b"code,name\n1,2\n")
    buf.name = "materials.csv"

    _parsed, errors = parse_and_validate_workbook(buf, SAMPLE_SPEC)

    assert len(errors) == 1
    assert errors[0].column == "file"


def test_rejects_oversize_file():
    buf = BytesIO(b"x" * (1024 * 1024 + 10))
    buf.name = "big.xlsx"

    _parsed, errors = parse_and_validate_workbook(buf, SAMPLE_SPEC, max_mb=1)

    assert len(errors) == 1
    assert errors[0].column == "file"


def test_rejects_template_version_mismatch():
    buf = _make_xlsx([["M-1", "Oil", "liter", "YES"]], version="v99")

    _parsed, errors = parse_and_validate_workbook(buf, SAMPLE_SPEC)

    assert len(errors) == 1
    assert errors[0].column == "template_version"


def test_rejects_missing_header_column():
    buf = _make_xlsx([["M-1", "Oil"]], headers=["code*", "name*"])

    _parsed, errors = parse_and_validate_workbook(buf, SAMPLE_SPEC)

    assert {err.column for err in errors} == {"uom", "active"}


def test_collects_all_row_errors_including_choices_and_required():
    buf = _make_xlsx(
        [
            ["M-1", "", "liter", "MAYBE"],
            ["", "Grease", "kg", "YES"],
        ]
    )

    _parsed, errors = parse_and_validate_workbook(buf, SAMPLE_SPEC)

    assert len(errors) == 3
    assert {(e.row, e.column) for e in errors} == {
        (2, "name"),
        (2, "active"),
        (3, "code"),
    }


def test_enforces_max_rows_limit():
    buf = _make_xlsx(
        [
            ["M-1", "Oil", "liter", "YES"],
            ["M-2", "Grease", "kg", "YES"],
            ["M-3", "Bolt", "pcs", "YES"],
        ]
    )

    _parsed, errors = parse_and_validate_workbook(buf, SAMPLE_SPEC, max_rows=2)

    assert len(errors) == 1
    assert errors[0].row == 4


@pytest.mark.django_db
def test_atomic_import_rejects_all_when_one_row_invalid():
    buf = _make_xlsx(
        [
            ["M-GOOD", "Good Oil", "liter", "YES"],
            ["M-BAD", "", "pcs", "YES"],
        ]
    )

    def commit(parsed):
        Material.objects.bulk_create(
            [
                Material(code=r["code"], name=r["name"], unit=r["uom"])
                for r in parsed["material"]
            ]
        )
        return {"material": len(parsed["material"])}

    result = run_atomic_import(buf, SAMPLE_SPEC, commit_fn=commit, max_mb=5)

    assert result.ok is False
    assert result.committed is False
    assert Material.objects.count() == 0


@pytest.mark.django_db
def test_atomic_import_commits_when_valid():
    buf = _make_xlsx(
        [
            ["M-1", "Oil", "liter", "YES"],
            ["M-2", "Grease", "kg", "NO"],
        ]
    )

    def commit(parsed):
        Material.objects.bulk_create(
            [
                Material(
                    code=r["code"],
                    name=r["name"],
                    unit=r["uom"],
                    is_active=r["active"] == "YES",
                )
                for r in parsed["material"]
            ]
        )
        return {"material": len(parsed["material"])}

    result = run_atomic_import(buf, SAMPLE_SPEC, commit_fn=commit, max_mb=5)

    assert result.ok is True
    assert result.committed is True
    assert result.counts == {"material": 2}
    assert Material.objects.count() == 2


@pytest.mark.django_db
def test_custom_validate_fn_prevents_commit():
    buf = _make_xlsx([["M-1", "Oil", "liter", "YES"]])

    def custom_validate(parsed):
        return [
            ImportErrorItem(
                sheet="material",
                row=2,
                column="code",
                value="M-1",
                reason="Already exists",
            )
        ]

    def commit(parsed):
        Material.objects.create(code="M-1", name="Oil", unit="liter")
        return {"material": 1}

    result = run_atomic_import(
        buf,
        SAMPLE_SPEC,
        validate_fn=custom_validate,
        commit_fn=commit,
        max_mb=5,
    )

    assert result.ok is False
    assert result.committed is False
    assert Material.objects.count() == 0


def test_sanitize_excel_cell_prefixes_formula_triggers():
    assert sanitize_excel_cell("=SUM(A1:A2)") == "'=SUM(A1:A2)"
    assert sanitize_excel_cell("+cmd") == "'+cmd"
    assert sanitize_excel_cell("-1+2") == "'-1+2"
    assert sanitize_excel_cell("@foo") == "'@foo"
    assert sanitize_excel_cell("normal") == "normal"
    assert sanitize_excel_cell(42) == 42
