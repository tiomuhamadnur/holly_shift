"""Excel import specs, validators, and committers for master data (P2-T14, FR-IMP-02)."""
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, time
from decimal import Decimal, InvalidOperation
from typing import Any

from django.utils.translation import gettext as _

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

from .models import ImportBatch
from .services import record_import_batch, run_atomic_import
from .specs import ColumnSpec, ImportErrorItem, ImportResult, SheetSpec, TemplateSpec

YES_NO = ("YES", "NO")
PERSONNEL_TYPES = ("ORGANIK", "TAD")


@dataclass(frozen=True)
class MasterImporter:
    spec: TemplateSpec
    validate_fn: Callable[[dict[str, list[dict[str, Any]]]], list[ImportErrorItem]]
    commit_fn: Callable[[dict[str, list[dict[str, Any]]]], dict[str, int]]


def _to_bool(val: Any) -> bool:
    return str(val).strip().upper() == "YES"


def _parse_time(val: Any) -> time | None:
    if isinstance(val, time):
        return val
    if isinstance(val, datetime):
        return val.time()
    text = str(val or "").strip()
    for fmt in ("%H:%M", "%H:%M:%S"):
        try:
            return datetime.strptime(text, fmt).time()
        except ValueError:
            continue
    return None


def _parse_positive_decimal(val: Any) -> Decimal | None:
    try:
        dec = Decimal(str(val).strip())
    except (InvalidOperation, ValueError):
        return None
    return dec if dec > 0 else None


def _parse_positive_int(val: Any) -> int | None:
    try:
        num = int(str(val).strip())
    except (ValueError, TypeError):
        return None
    return num if num > 0 else None


def _err(sheet: str, row: int, column: str, value: Any, reason: str) -> ImportErrorItem:
    return ImportErrorItem(sheet=sheet, row=row, column=column, value=value, reason=reason)


def _check_unique_codes(
    rows: list[dict[str, Any]],
    sheet: str,
    model,
    errors: list[ImportErrorItem],
    *,
    field: str = "code",
) -> None:
    seen: set[str] = set()
    existing = set(model.objects.values_list(field, flat=True))
    for row in rows:
        code = str(row[field]).strip()
        if code in seen:
            errors.append(
                _err(sheet, row["_row"], field, code, str(_("Duplicate code in file.")))
            )
        elif code in existing:
            errors.append(
                _err(sheet, row["_row"], field, code, str(_("Code already exists.")))
            )
        seen.add(code)


# --- 1. Personnel ---
PERSONNEL_SPEC = TemplateSpec(
    key="personnel",
    title="Personnel Master",
    version="v1",
    sheets=(
        SheetSpec(
            name="personnel",
            columns=(
                ColumnSpec("code", required=True, example="EMP-001"),
                ColumnSpec("name", required=True, example="Budi Santoso"),
                ColumnSpec("type", required=True, choices=PERSONNEL_TYPES, example="ORGANIK"),
                ColumnSpec("position", example="Technician"),
                ColumnSpec("phone", example="081234567890"),
                ColumnSpec("active", required=True, choices=YES_NO, example="YES"),
            ),
        ),
    ),
)


def _validate_personnel(parsed: dict[str, list[dict[str, Any]]]) -> list[ImportErrorItem]:
    errors: list[ImportErrorItem] = []
    _check_unique_codes(parsed["personnel"], "personnel", Personnel, errors)
    return errors


def _commit_personnel(parsed: dict[str, list[dict[str, Any]]]) -> dict[str, int]:
    objs = [
        Personnel(
            code=r["code"],
            name=r["name"],
            type=r["type"],
            position=str(r["position"] or ""),
            phone=str(r["phone"] or ""),
            is_active=_to_bool(r["active"]),
        )
        for r in parsed["personnel"]
    ]
    Personnel.objects.bulk_create(objs, batch_size=500)
    return {"personnel": len(objs)}


# --- 2. Shift ---
SHIFT_SPEC = TemplateSpec(
    key="shift",
    title="Shift Master",
    version="v1",
    sheets=(
        SheetSpec(
            name="shift",
            columns=(
                ColumnSpec("code", required=True, example="S1"),
                ColumnSpec("name", required=True, example="Shift 1"),
                ColumnSpec("start_time", required=True, example="06:00", description="HH:MM"),
                ColumnSpec("end_time", required=True, example="15:00", description="HH:MM"),
                ColumnSpec("spans_midnight", required=True, choices=YES_NO, example="NO"),
                ColumnSpec("order", required=True, example=1),
            ),
        ),
    ),
)


def _validate_shift(parsed: dict[str, list[dict[str, Any]]]) -> list[ImportErrorItem]:
    errors: list[ImportErrorItem] = []
    rows = parsed["shift"]
    _check_unique_codes(rows, "shift", Shift, errors)
    seen_orders: set[int] = set()
    existing_orders = set(Shift.objects.values_list("order", flat=True))
    for r in rows:
        start = _parse_time(r["start_time"])
        end = _parse_time(r["end_time"])
        spans = _to_bool(r["spans_midnight"])
        if start is None:
            errors.append(
                _err(
                    "shift",
                    r["_row"],
                    "start_time",
                    r["start_time"],
                    str(_("Invalid time format (HH:MM).")),
                )
            )
        if end is None:
            errors.append(
                _err(
                    "shift",
                    r["_row"],
                    "end_time",
                    r["end_time"],
                    str(_("Invalid time format (HH:MM).")),
                )
            )
        if start and end:
            if spans and end >= start:
                errors.append(
                    _err(
                        "shift",
                        r["_row"],
                        "end_time",
                        r["end_time"],
                        str(_("Shift spanning midnight must end before it starts.")),
                    )
                )
            elif not spans and end <= start:
                errors.append(
                    _err(
                        "shift",
                        r["_row"],
                        "end_time",
                        r["end_time"],
                        str(_("Shift must end after it starts unless it spans midnight.")),
                    )
                )
        order = _parse_positive_int(r["order"])
        if order is None:
            errors.append(
                _err(
                    "shift",
                    r["_row"],
                    "order",
                    r["order"],
                    str(_("Order must be a positive integer.")),
                )
            )
        elif order in seen_orders or order in existing_orders:
            errors.append(
                _err("shift", r["_row"], "order", r["order"], str(_("Order already used.")))
            )
        else:
            seen_orders.add(order)
    return errors


def _commit_shift(parsed: dict[str, list[dict[str, Any]]]) -> dict[str, int]:
    objs = [
        Shift(
            code=r["code"],
            name=r["name"],
            start_time=_parse_time(r["start_time"]),
            end_time=_parse_time(r["end_time"]),
            spans_midnight=_to_bool(r["spans_midnight"]),
            order=int(r["order"]),
        )
        for r in parsed["shift"]
    ]
    Shift.objects.bulk_create(objs, batch_size=500)
    return {"shift": len(objs)}


# --- 3. Functional Location ---
FLOC_SPEC = TemplateSpec(
    key="floc",
    title="Functional Location Master",
    version="v1",
    sheets=(
        SheetSpec(
            name="floc",
            columns=(
                ColumnSpec("code", required=True, example="FL-001"),
                ColumnSpec("name", required=True, example="Main Station"),
                ColumnSpec("parent_code", example=""),
                ColumnSpec("active", required=True, choices=YES_NO, example="YES"),
            ),
        ),
    ),
)


def _validate_floc(parsed: dict[str, list[dict[str, Any]]]) -> list[ImportErrorItem]:
    errors: list[ImportErrorItem] = []
    rows = parsed["floc"]
    _check_unique_codes(rows, "floc", FunctionalLocation, errors)
    active_db = set(
        FunctionalLocation.objects.filter(is_active=True).values_list("code", flat=True)
    )
    in_file_active = {str(r["code"]).strip() for r in rows if _to_bool(r["active"])}
    parent_map = {str(r["code"]).strip(): str(r["parent_code"] or "").strip() for r in rows}
    for r in rows:
        code = str(r["code"]).strip()
        parent_code = str(r["parent_code"] or "").strip()
        if not parent_code:
            continue
        if parent_code == code:
            errors.append(
                _err(
                    "floc",
                    r["_row"],
                    "parent_code",
                    parent_code,
                    str(_("Cannot reference itself as parent.")),
                )
            )
        elif parent_code not in active_db and parent_code not in in_file_active:
            errors.append(
                _err(
                    "floc",
                    r["_row"],
                    "parent_code",
                    parent_code,
                    str(_("Parent location not found or inactive.")),
                )
            )
        else:
            seen = {code}
            cur = parent_code
            while cur in parent_map and parent_map[cur]:
                if cur in seen:
                    errors.append(
                        _err(
                            "floc",
                            r["_row"],
                            "parent_code",
                            parent_code,
                            str(_("Parent would create a cycle.")),
                        )
                    )
                    break
                seen.add(cur)
                cur = parent_map[cur]
    return errors


def _commit_floc(parsed: dict[str, list[dict[str, Any]]]) -> dict[str, int]:
    rows = parsed["floc"]
    objs = [
        FunctionalLocation(code=r["code"], name=r["name"], is_active=_to_bool(r["active"]))
        for r in rows
    ]
    FunctionalLocation.objects.bulk_create(objs, batch_size=500)
    floc_by_code = {f.code: f for f in FunctionalLocation.objects.all()}
    to_update = []
    for r in rows:
        parent_code = str(r["parent_code"] or "").strip()
        if parent_code:
            obj = floc_by_code[r["code"]]
            obj.parent = floc_by_code[parent_code]
            to_update.append(obj)
    if to_update:
        FunctionalLocation.objects.bulk_update(to_update, ["parent"], batch_size=500)
    return {"floc": len(objs)}


# --- 4. Equipment ---
EQUIPMENT_SPEC = TemplateSpec(
    key="equipment",
    title="Equipment Master",
    version="v1",
    sheets=(
        SheetSpec(
            name="equipment",
            columns=(
                ColumnSpec("code", required=True, example="EQ-001"),
                ColumnSpec("name", required=True, example="Chiller Pump"),
                ColumnSpec("category", example="HVAC"),
                ColumnSpec("floc_code", example="FL-001"),
                ColumnSpec("active", required=True, choices=YES_NO, example="YES"),
            ),
        ),
    ),
)


def _validate_equipment(parsed: dict[str, list[dict[str, Any]]]) -> list[ImportErrorItem]:
    errors: list[ImportErrorItem] = []
    rows = parsed["equipment"]
    _check_unique_codes(rows, "equipment", Equipment, errors)
    active_flocs = set(
        FunctionalLocation.objects.filter(is_active=True).values_list("code", flat=True)
    )
    for r in rows:
        floc_code = str(r["floc_code"] or "").strip()
        if floc_code and floc_code not in active_flocs:
            errors.append(
                _err(
                    "equipment",
                    r["_row"],
                    "floc_code",
                    floc_code,
                    str(_("Functional location not found or inactive.")),
                )
            )
    return errors


def _commit_equipment(parsed: dict[str, list[dict[str, Any]]]) -> dict[str, int]:
    floc_map = {f.code: f for f in FunctionalLocation.objects.filter(is_active=True)}
    objs = [
        Equipment(
            code=r["code"],
            name=r["name"],
            category=str(r["category"] or ""),
            default_location=floc_map.get(str(r["floc_code"] or "").strip()),
            is_active=_to_bool(r["active"]),
        )
        for r in parsed["equipment"]
    ]
    Equipment.objects.bulk_create(objs, batch_size=500)
    return {"equipment": len(objs)}


# --- 5. Material ---
MATERIAL_SPEC = TemplateSpec(
    key="material",
    title="Material Master",
    version="v1",
    sheets=(
        SheetSpec(
            name="material",
            columns=(
                ColumnSpec("code", required=True, example="MAT-001"),
                ColumnSpec("name", required=True, example="Grease"),
                ColumnSpec("uom", required=True, example="kg"),
                ColumnSpec("active", required=True, choices=YES_NO, example="YES"),
            ),
        ),
    ),
)


def _validate_material(parsed: dict[str, list[dict[str, Any]]]) -> list[ImportErrorItem]:
    errors: list[ImportErrorItem] = []
    _check_unique_codes(parsed["material"], "material", Material, errors)
    return errors


def _commit_material(parsed: dict[str, list[dict[str, Any]]]) -> dict[str, int]:
    objs = [
        Material(code=r["code"], name=r["name"], unit=r["uom"], is_active=_to_bool(r["active"]))
        for r in parsed["material"]
    ]
    Material.objects.bulk_create(objs, batch_size=500)
    return {"material": len(objs)}


# --- 6. Tool ---
TOOL_SPEC = TemplateSpec(
    key="tool",
    title="Tools Master",
    version="v1",
    sheets=(
        SheetSpec(
            name="tool",
            columns=(
                ColumnSpec("code", required=True, example="TL-001"),
                ColumnSpec("name", required=True, example="Torque Wrench"),
                ColumnSpec("uom", required=True, example="unit"),
                ColumnSpec("active", required=True, choices=YES_NO, example="YES"),
            ),
        ),
    ),
)


def _validate_tool(parsed: dict[str, list[dict[str, Any]]]) -> list[ImportErrorItem]:
    errors: list[ImportErrorItem] = []
    _check_unique_codes(parsed["tool"], "tool", Tool, errors)
    return errors


def _commit_tool(parsed: dict[str, list[dict[str, Any]]]) -> dict[str, int]:
    objs = [
        Tool(code=r["code"], name=r["name"], unit=r["uom"], is_active=_to_bool(r["active"]))
        for r in parsed["tool"]
    ]
    Tool.objects.bulk_create(objs, batch_size=500)
    return {"tool": len(objs)}


# --- 7. Job Template (3 sheets) ---
JOB_TEMPLATE_SPEC = TemplateSpec(
    key="template",
    title="Job Template Master",
    version="v1",
    sheets=(
        SheetSpec(
            name="template",
            columns=(
                ColumnSpec("code", required=True, example="TPL-001"),
                ColumnSpec("name", required=True, example="Monthly Pump PM"),
                ColumnSpec("description", example="Check bearings and lubricate"),
                ColumnSpec("equipment_code", example="EQ-001"),
                ColumnSpec("floc_code", example="FL-001"),
            ),
        ),
        SheetSpec(
            name="template_material",
            columns=(
                ColumnSpec("template_code", required=True, example="TPL-001"),
                ColumnSpec("material_code", required=True, example="MAT-001"),
                ColumnSpec("qty", required=True, example=2),
            ),
        ),
        SheetSpec(
            name="template_tool",
            columns=(
                ColumnSpec("template_code", required=True, example="TPL-001"),
                ColumnSpec("tool_code", required=True, example="TL-001"),
                ColumnSpec("qty", required=True, example=1),
            ),
        ),
    ),
)


def _validate_template_items(
    rows: list[dict[str, Any]],
    *,
    sheet: str,
    code_col: str,
    valid_templates: set[str],
    valid_items: set[str],
    item_label: str,
    errors: list[ImportErrorItem],
) -> None:
    seen: set[tuple[str, str]] = set()
    for r in rows:
        tpl_code = str(r["template_code"]).strip()
        item_code = str(r[code_col]).strip()
        if tpl_code not in valid_templates:
            errors.append(
                _err(
                    sheet,
                    r["_row"],
                    "template_code",
                    tpl_code,
                    str(_("Template code not found.")),
                )
            )
        if item_code not in valid_items:
            errors.append(
                _err(
                    sheet,
                    r["_row"],
                    code_col,
                    item_code,
                    str(_("%(item)s not found or inactive.") % {"item": item_label}),
                )
            )
        if _parse_positive_decimal(r["qty"]) is None:
            errors.append(
                _err(
                    sheet,
                    r["_row"],
                    "qty",
                    r["qty"],
                    str(_("Qty must be greater than 0.")),
                )
            )
        key = (tpl_code, item_code)
        if key in seen:
            errors.append(
                _err(
                    sheet,
                    r["_row"],
                    code_col,
                    item_code,
                    str(_("Duplicate item for this template.")),
                )
            )
        seen.add(key)


def _validate_job_template(parsed: dict[str, list[dict[str, Any]]]) -> list[ImportErrorItem]:
    errors: list[ImportErrorItem] = []
    tpl_rows = parsed["template"]
    _check_unique_codes(tpl_rows, "template", JobTemplate, errors)
    active_eq = set(Equipment.objects.filter(is_active=True).values_list("code", flat=True))
    active_floc = set(
        FunctionalLocation.objects.filter(is_active=True).values_list("code", flat=True)
    )
    for r in tpl_rows:
        eq_code = str(r["equipment_code"] or "").strip()
        floc_code = str(r["floc_code"] or "").strip()
        if eq_code and eq_code not in active_eq:
            errors.append(
                _err(
                    "template",
                    r["_row"],
                    "equipment_code",
                    eq_code,
                    str(_("Equipment not found or inactive.")),
                )
            )
        if floc_code and floc_code not in active_floc:
            errors.append(
                _err(
                    "template",
                    r["_row"],
                    "floc_code",
                    floc_code,
                    str(_("Functional location not found or inactive.")),
                )
            )

    valid_templates = {str(r["code"]).strip() for r in tpl_rows}
    active_mat = set(Material.objects.filter(is_active=True).values_list("code", flat=True))
    active_tool = set(Tool.objects.filter(is_active=True).values_list("code", flat=True))
    _validate_template_items(
        parsed["template_material"],
        sheet="template_material",
        code_col="material_code",
        valid_templates=valid_templates,
        valid_items=active_mat,
        item_label=str(_("Material")),
        errors=errors,
    )
    _validate_template_items(
        parsed["template_tool"],
        sheet="template_tool",
        code_col="tool_code",
        valid_templates=valid_templates,
        valid_items=active_tool,
        item_label=str(_("Tool")),
        errors=errors,
    )
    return errors


def _commit_job_template(parsed: dict[str, list[dict[str, Any]]]) -> dict[str, int]:
    eq_map = {e.code: e for e in Equipment.objects.filter(is_active=True)}
    floc_map = {f.code: f for f in FunctionalLocation.objects.filter(is_active=True)}
    tpl_objs = [
        JobTemplate(
            code=r["code"],
            name=r["name"],
            description=str(r["description"] or ""),
            default_equipment=eq_map.get(str(r["equipment_code"] or "").strip()),
            default_location=floc_map.get(str(r["floc_code"] or "").strip()),
        )
        for r in parsed["template"]
    ]
    JobTemplate.objects.bulk_create(tpl_objs, batch_size=500)
    tpl_map = {t.code: t for t in JobTemplate.objects.filter(code__in=[t.code for t in tpl_objs])}
    mat_map = {m.code: m for m in Material.objects.filter(is_active=True)}
    tool_map = {t.code: t for t in Tool.objects.filter(is_active=True)}

    mat_items = [
        JobTemplateMaterial(
            template=tpl_map[r["template_code"]],
            material=mat_map[r["material_code"]],
            qty=_parse_positive_decimal(r["qty"]),
        )
        for r in parsed["template_material"]
    ]
    tool_items = [
        JobTemplateTool(
            template=tpl_map[r["template_code"]],
            tool=tool_map[r["tool_code"]],
            qty=_parse_positive_decimal(r["qty"]),
        )
        for r in parsed["template_tool"]
    ]
    JobTemplateMaterial.objects.bulk_create(mat_items, batch_size=500)
    JobTemplateTool.objects.bulk_create(tool_items, batch_size=500)
    return {
        "template": len(tpl_objs),
        "template_material": len(mat_items),
        "template_tool": len(tool_items),
    }


MASTER_IMPORTERS: dict[str, MasterImporter] = {
    "personnel": MasterImporter(PERSONNEL_SPEC, _validate_personnel, _commit_personnel),
    "shift": MasterImporter(SHIFT_SPEC, _validate_shift, _commit_shift),
    "floc": MasterImporter(FLOC_SPEC, _validate_floc, _commit_floc),
    "equipment": MasterImporter(EQUIPMENT_SPEC, _validate_equipment, _commit_equipment),
    "material": MasterImporter(MATERIAL_SPEC, _validate_material, _commit_material),
    "tool": MasterImporter(TOOL_SPEC, _validate_tool, _commit_tool),
    "template": MasterImporter(JOB_TEMPLATE_SPEC, _validate_job_template, _commit_job_template),
}


def import_master_workbook(
    key: str,
    file_obj,
    *,
    filename: str = "",
    actor=None,
    request=None,
) -> tuple[ImportResult, ImportBatch]:
    """Run atomic validation/import for a master key and record history + audit."""
    importer = MASTER_IMPORTERS[key]
    result = run_atomic_import(
        file_obj,
        importer.spec,
        validate_fn=importer.validate_fn,
        commit_fn=importer.commit_fn,
    )
    batch = record_import_batch(
        result=result,
        filename=filename or getattr(file_obj, "name", f"{key}.xlsx"),
        actor=actor,
        request=request,
    )
    return result, batch
