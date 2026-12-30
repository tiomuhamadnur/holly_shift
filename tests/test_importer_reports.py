"""Tests for import error reports (P2-T11, FR-IMP-04, -06)."""
import csv
from io import BytesIO, StringIO

from openpyxl import load_workbook

from apps.importer.reports import (
    build_error_report_csv,
    build_error_report_xlsx,
    error_report_response,
)
from apps.importer.specs import ImportErrorItem


def _sample_errors():
    return [
        ImportErrorItem(
            sheet="material",
            row=2,
            column="code",
            value="=CMD('calc')",
            reason="Duplicate code",
        ),
        ImportErrorItem(
            sheet="material",
            row=5,
            column="qty",
            value="-1",
            reason="Must be greater than 0",
        ),
    ]


def test_build_error_report_xlsx_sanitizes_formula_injection():
    buf = build_error_report_xlsx(_sample_errors())
    wb = load_workbook(BytesIO(buf.getvalue()))
    ws = wb.active

    rows = list(ws.iter_rows(values_only=True))
    assert rows[0] == ("Sheet", "Row", "Column", "Value", "Reason")
    assert rows[1] == ("material", 2, "code", "'=CMD('calc')", "Duplicate code")
    assert rows[2] == ("material", 5, "qty", "'-1", "Must be greater than 0")


def test_build_error_report_csv_sanitizes_formula_injection():
    content = build_error_report_csv(_sample_errors())
    rows = list(csv.reader(StringIO(content)))

    assert rows[0] == ["Sheet", "Row", "Column", "Value", "Reason"]
    assert rows[1][3] == "'=CMD('calc')"
    assert rows[2][3] == "'-1"


def test_error_report_response_xlsx_and_csv_headers():
    xlsx_resp = error_report_response(_sample_errors(), fmt="xlsx", filename_stem="mat-err")
    assert xlsx_resp.status_code == 200
    assert (
        xlsx_resp["Content-Type"]
        == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    assert 'filename="mat-err.xlsx"' in xlsx_resp["Content-Disposition"]

    csv_resp = error_report_response(_sample_errors(), fmt="csv", filename_stem="mat-err")
    assert csv_resp.status_code == 200
    assert csv_resp["Content-Type"].startswith("text/csv")
    assert 'filename="mat-err.csv"' in csv_resp["Content-Disposition"]
