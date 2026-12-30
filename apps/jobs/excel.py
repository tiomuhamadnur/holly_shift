"""3-sheet Job Excel template and atomic import (FR-JOB-11, BRD Appendix A)."""
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from io import BytesIO
from typing import Any

from django.utils.translation import gettext as _

from apps.importer.models import ImportBatch
from apps.importer.services import (
    generate_template_workbook,
    record_import_batch,
    run_atomic_import,
)
from apps.importer.specs import (
    ColumnSpec,
    ImportErrorItem,
    ImportResult,
    SheetSpec,
    TemplateSpec,
)
from apps.master.models import (
    Equipment,
    FunctionalLocation,
    JobTemplate,
    Material,
    Personnel,
    Shift,
    Tool,
)

from .services import add_job_material, add_job_tool, create_job

JOB_TEMPLATE_SPEC = TemplateSpec(
    key="job",
    title="Jobs (3 sheets)",
    version="v1",
    sheets=(
        SheetSpec(
            name="job",
            columns=(
                ColumnSpec("job_ref", required=True, example="J1"),
                ColumnSpec("template_code", required=False, example=""),
                ColumnSpec("title", required=True, example="Inspect pump"),
                ColumnSpec("description", required=False, example="Check pressure"),
                ColumnSpec("work_date", required=True, example="2027-02-01"),
                ColumnSpec("shift_code", required=True, example="S1"),
                ColumnSpec("equipment_code", required=False, example="EQ-1"),
                ColumnSpec("floc_code", required=False, example="FL-1"),
                ColumnSpec("assignee_codes", required=True, example="P001;P002"),
            ),
        ),
        SheetSpec(
            name="job_material",
            columns=(
                ColumnSpec("job_ref", required=True, example="J1"),
                ColumnSpec("material_code", required=True, example="MAT-1"),
                ColumnSpec("qty", required=True, example="2"),
            ),
        ),
        SheetSpec(
            name="job_tool",
            columns=(
                ColumnSpec("job_ref", required=True, example="J1"),
                ColumnSpec("tool_code", required=True, example="TL-1"),
                ColumnSpec("qty", required=True, example="1"),
            ),
        ),
    ),
)


def _parse_date(raw: Any) -> date | None:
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


def _parse_positive_decimal(raw: Any) -> Decimal | None:
    try:
        val = Decimal(str(raw).strip())
    except (InvalidOperation, ValueError, AttributeError):
        return None
    return val if val > 0 else None


def _validate_job_rows(parsed: dict[str, list[dict[str, Any]]]) -> list[ImportErrorItem]:
    errors: list[ImportErrorItem] = []
    shifts = {s.code: s for s in Shift.objects.filter(is_active=True)}
    people = {p.code: p for p in Personnel.objects.only("id", "code", "is_active")}
    templates = {t.code: t for t in JobTemplate.objects.filter(is_active=True)}
    equipments = {e.code: e for e in Equipment.objects.filter(is_active=True)}
    flocs = {f.code: f for f in FunctionalLocation.objects.filter(is_active=True)}
    materials = {m.code: m for m in Material.objects.filter(is_active=True)}
    tools = {t.code: t for t in Tool.objects.filter(is_active=True)}

    job_refs: set[str] = set()
    for idx, row in enumerate(parsed.get("job", []), start=2):
        ref = str(row.get("job_ref") or "").strip()
        if ref in job_refs:
            errors.append(
                ImportErrorItem("job", idx, "job_ref", ref, str(_("Duplicate job_ref in file.")))
            )
        job_refs.add(ref)

        if _parse_date(row.get("work_date")) is None:
            errors.append(
                ImportErrorItem(
                    "job", idx, "work_date", row.get("work_date"), str(_("Invalid date."))
                )
            )
        shift_code = str(row.get("shift_code") or "").strip().upper()
        if shift_code not in shifts:
            errors.append(
                ImportErrorItem(
                    "job", idx, "shift_code", shift_code, str(_("Unknown or inactive shift."))
                )
            )
        tpl_code = str(row.get("template_code") or "").strip()
        if tpl_code and tpl_code not in templates:
            errors.append(
                ImportErrorItem(
                    "job", idx, "template_code", tpl_code, str(_("Unknown template code."))
                )
            )
        eq_code = str(row.get("equipment_code") or "").strip()
        if eq_code and eq_code not in equipments:
            errors.append(
                ImportErrorItem(
                    "job", idx, "equipment_code", eq_code, str(_("Unknown equipment code."))
                )
            )
        floc_code = str(row.get("floc_code") or "").strip()
        if floc_code and floc_code not in flocs:
            errors.append(
                ImportErrorItem("job", idx, "floc_code", floc_code, str(_("Unknown floc code.")))
            )
        raw_codes = str(row.get("assignee_codes") or "")
        codes = [c.strip() for c in raw_codes.split(";") if c.strip()]
        if not codes:
            errors.append(
                ImportErrorItem(
                    "job", idx, "assignee_codes", raw_codes, str(_("At least one assignee."))
                )
            )
        for code in codes:
            person = people.get(code)
            if person is None or not person.is_active:
                errors.append(
                    ImportErrorItem(
                        "job",
                        idx,
                        "assignee_codes",
                        code,
                        str(_("Unknown or inactive personnel code.")),
                    )
                )

    for idx, row in enumerate(parsed.get("job_material", []), start=2):
        ref = str(row.get("job_ref") or "").strip()
        if ref not in job_refs:
            errors.append(
                ImportErrorItem("job_material", idx, "job_ref", ref, str(_("Unknown job_ref.")))
            )
        m_code = str(row.get("material_code") or "").strip()
        if m_code not in materials:
            errors.append(
                ImportErrorItem(
                    "job_material", idx, "material_code", m_code, str(_("Unknown material code."))
                )
            )
        if _parse_positive_decimal(row.get("qty")) is None:
            errors.append(
                ImportErrorItem("job_material", idx, "qty", row.get("qty"), str(_("qty must > 0.")))
            )

    for idx, row in enumerate(parsed.get("job_tool", []), start=2):
        ref = str(row.get("job_ref") or "").strip()
        if ref not in job_refs:
            errors.append(
                ImportErrorItem("job_tool", idx, "job_ref", ref, str(_("Unknown job_ref.")))
            )
        t_code = str(row.get("tool_code") or "").strip()
        if t_code not in tools:
            errors.append(
                ImportErrorItem(
                    "job_tool", idx, "tool_code", t_code, str(_("Unknown tool code."))
                )
            )
        if _parse_positive_decimal(row.get("qty")) is None:
            errors.append(
                ImportErrorItem("job_tool", idx, "qty", row.get("qty"), str(_("qty must > 0.")))
            )

    return errors


def _commit_job_rows(
    parsed: dict[str, list[dict[str, Any]]],
    actor,
    request=None,
) -> dict[str, int]:
    shifts = {s.code: s for s in Shift.objects.filter(is_active=True)}
    people = {p.code: p for p in Personnel.objects.filter(is_active=True)}
    templates = {t.code: t for t in JobTemplate.objects.filter(is_active=True)}
    equipments = {e.code: e for e in Equipment.objects.filter(is_active=True)}
    flocs = {f.code: f for f in FunctionalLocation.objects.filter(is_active=True)}
    materials = {m.code: m for m in Material.objects.filter(is_active=True)}
    tools = {t.code: t for t in Tool.objects.filter(is_active=True)}

    created_jobs = {}
    for row in parsed.get("job", []):
        ref = str(row["job_ref"]).strip()
        assignee_codes = [c.strip() for c in str(row["assignee_codes"]).split(";") if c.strip()]
        assignees = [people[c] for c in assignee_codes]
        tpl_code = str(row.get("template_code") or "").strip()
        eq_code = str(row.get("equipment_code") or "").strip()
        floc_code = str(row.get("floc_code") or "").strip()
        job, _off = create_job(
            title=str(row["title"]).strip(),
            description=str(row.get("description") or "").strip(),
            template=templates.get(tpl_code) if tpl_code else None,
            equipment=equipments.get(eq_code) if eq_code else None,
            functional_location=flocs.get(floc_code) if floc_code else None,
            work_date=_parse_date(row["work_date"]),
            shift=shifts[str(row["shift_code"]).strip().upper()],
            assignees=assignees,
            actor=actor,
            request=request,
        )
        created_jobs[ref] = job

    mat_count = 0
    for row in parsed.get("job_material", []):
        job = created_jobs[str(row["job_ref"]).strip()]
        mat = materials[str(row["material_code"]).strip()]
        qty = _parse_positive_decimal(row["qty"])
        add_job_material(job, mat, qty, actor, request=request)
        mat_count += 1

    tool_count = 0
    for row in parsed.get("job_tool", []):
        job = created_jobs[str(row["job_ref"]).strip()]
        tool = tools[str(row["tool_code"]).strip()]
        qty = _parse_positive_decimal(row["qty"])
        add_job_tool(job, tool, qty, actor, request=request)
        tool_count += 1

    return {"job": len(created_jobs), "job_material": mat_count, "job_tool": tool_count}


def generate_job_template() -> BytesIO:
    """Generate the standard v1 3-sheet job Excel template workbook."""
    return generate_template_workbook(JOB_TEMPLATE_SPEC)


def import_jobs_xlsx(file_obj, actor, request=None) -> tuple[ImportResult, ImportBatch]:
    """Validate and atomically import a 3-sheet job Excel file (FR-JOB-11)."""
    result = run_atomic_import(
        file_obj,
        JOB_TEMPLATE_SPEC,
        validate_fn=_validate_job_rows,
        commit_fn=lambda parsed: _commit_job_rows(parsed, actor, request=request),
    )
    filename = getattr(file_obj, "name", "jobs.xlsx")
    batch = record_import_batch(result=result, filename=filename, actor=actor, request=request)
    return result, batch
