"""Excel exporters for master data with formula-injection sanitization (P2-T15, FR-MD-08)."""
from io import BytesIO
from typing import Any

from django.http import HttpResponse
from openpyxl import Workbook

from apps.master.models import (
    Equipment,
    FunctionalLocation,
    JobTemplate,
    JobTemplateMaterial,
    JobTemplateTool,
    Material,
    Personnel,
    Shift,
    Tool,
)

from .services import sanitize_excel_cell


def _yes_no(flag: bool) -> str:
    return "YES" if flag else "NO"


def _write_sheet(wb: Workbook, title: str, headers: list[str], rows: list[list[Any]]) -> None:
    ws = wb.create_sheet(title=title)
    ws.append(headers)
    for row in rows:
        ws.append([sanitize_excel_cell(val) for val in row])


def _export_personnel(wb: Workbook) -> None:
    rows = [
        [p.code, p.name, p.type, p.position, p.phone, _yes_no(p.is_active)]
        for p in Personnel.objects.order_by("code")
    ]
    _write_sheet(wb, "personnel", ["code", "name", "type", "position", "phone", "active"], rows)


def _export_shift(wb: Workbook) -> None:
    rows = [
        [
            s.code,
            s.name,
            s.start_time.strftime("%H:%M"),
            s.end_time.strftime("%H:%M"),
            _yes_no(s.spans_midnight),
            s.order,
        ]
        for s in Shift.objects.order_by("order")
    ]
    _write_sheet(
        wb,
        "shift",
        ["code", "name", "start_time", "end_time", "spans_midnight", "order"],
        rows,
    )


def _export_floc(wb: Workbook) -> None:
    rows = [
        [
            f.code,
            f.name,
            f.parent.code if f.parent else "",
            _yes_no(f.is_active),
        ]
        for f in FunctionalLocation.objects.select_related("parent").order_by("code")
    ]
    _write_sheet(wb, "floc", ["code", "name", "parent_code", "active"], rows)


def _export_equipment(wb: Workbook) -> None:
    rows = [
        [
            e.code,
            e.name,
            e.category,
            e.default_location.code if e.default_location else "",
            _yes_no(e.is_active),
        ]
        for e in Equipment.objects.select_related("default_location").order_by("code")
    ]
    _write_sheet(wb, "equipment", ["code", "name", "category", "floc_code", "active"], rows)


def _export_material(wb: Workbook) -> None:
    rows = [
        [m.code, m.name, m.unit, _yes_no(m.is_active)]
        for m in Material.objects.order_by("code")
    ]
    _write_sheet(wb, "material", ["code", "name", "uom", "active"], rows)


def _export_tool(wb: Workbook) -> None:
    rows = [
        [t.code, t.name, t.unit, _yes_no(t.is_active)]
        for t in Tool.objects.order_by("code")
    ]
    _write_sheet(wb, "tool", ["code", "name", "uom", "active"], rows)


def _export_template(wb: Workbook) -> None:
    tpl_rows = [
        [
            t.code,
            t.name,
            t.description,
            t.default_equipment.code if t.default_equipment else "",
            t.default_location.code if t.default_location else "",
        ]
        for t in JobTemplate.objects.select_related(
            "default_equipment", "default_location"
        ).order_by("code")
    ]
    _write_sheet(
        wb,
        "template",
        ["code", "name", "description", "equipment_code", "floc_code"],
        tpl_rows,
    )
    mat_rows = [
        [i.template.code, i.material.code, float(i.qty)]
        for i in JobTemplateMaterial.objects.select_related("template", "material").order_by(
            "template__code", "material__code"
        )
    ]
    _write_sheet(wb, "template_material", ["template_code", "material_code", "qty"], mat_rows)
    tool_rows = [
        [i.template.code, i.tool.code, float(i.qty)]
        for i in JobTemplateTool.objects.select_related("template", "tool").order_by(
            "template__code", "tool__code"
        )
    ]
    _write_sheet(wb, "template_tool", ["template_code", "tool_code", "qty"], tool_rows)


MASTER_EXPORTERS = {
    "personnel": _export_personnel,
    "shift": _export_shift,
    "floc": _export_floc,
    "equipment": _export_equipment,
    "material": _export_material,
    "tool": _export_tool,
    "template": _export_template,
}


def export_master_workbook(key: str) -> BytesIO:
    """Export the requested master data table(s) into a sanitized .xlsx stream."""
    wb = Workbook()
    wb.remove(wb.active)
    MASTER_EXPORTERS[key](wb)
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output


def export_master_response(key: str) -> HttpResponse:
    """Return an HTTP attachment response containing the exported master .xlsx."""
    stream = export_master_workbook(key)
    response = HttpResponse(
        stream.getvalue(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response["Content-Disposition"] = f'attachment; filename="{key}-export.xlsx"'
    return response
