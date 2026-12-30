"""Downloadable Excel/CSV error reports for imports (FR-IMP-04, -06)."""
import csv
from io import BytesIO, StringIO

from django.http import HttpResponse
from django.utils.translation import gettext as _
from openpyxl import Workbook

from .services import sanitize_excel_cell
from .specs import ImportErrorItem


def _headers() -> list[str]:
    return [
        str(_("Sheet")),
        str(_("Row")),
        str(_("Column")),
        str(_("Value")),
        str(_("Reason")),
    ]


def _error_row(err: ImportErrorItem) -> list:
    return [
        sanitize_excel_cell(err.sheet),
        err.row,
        sanitize_excel_cell(err.column),
        sanitize_excel_cell("" if err.value is None else str(err.value)),
        sanitize_excel_cell(err.reason),
    ]


def build_error_report_xlsx(errors: list[ImportErrorItem]) -> BytesIO:
    """Build a sanitized .xlsx error report with translated headers."""
    wb = Workbook()
    ws = wb.active
    ws.title = str(_("Import errors"))[:31]
    ws.append(_headers())
    for err in errors:
        ws.append(_error_row(err))

    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output


def build_error_report_csv(errors: list[ImportErrorItem]) -> str:
    """Build a sanitized UTF-8 CSV error report with translated headers."""
    buffer = StringIO()
    writer = csv.writer(buffer)
    writer.writerow(_headers())
    for err in errors:
        writer.writerow(_error_row(err))
    return buffer.getvalue()


def error_report_response(
    errors: list[ImportErrorItem],
    *,
    fmt: str = "xlsx",
    filename_stem: str = "import-errors",
) -> HttpResponse:
    """Return an HTTP download response for import errors in xlsx or csv format."""
    if fmt.lower() == "csv":
        body = build_error_report_csv(errors)
        response = HttpResponse(body, content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = f'attachment; filename="{filename_stem}.csv"'
        return response

    stream = build_error_report_xlsx(errors)
    response = HttpResponse(
        stream.getvalue(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response["Content-Disposition"] = f'attachment; filename="{filename_stem}.xlsx"'
    return response
