"""Tests for 6 master importers + 3-sheet job template + exporters (P2-T14, P2-T15)."""
from datetime import time
from decimal import Decimal
from io import BytesIO

import pytest
from django.urls import reverse
from openpyxl import load_workbook

from apps.accounts.models import Permission, Role, User
from apps.importer.exporters import export_master_workbook
from apps.importer.master_importers import MASTER_IMPORTERS, import_master_workbook
from apps.importer.services import generate_template_workbook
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


def _make_workbook(key: str, sheet_rows: dict[str, list[list]]):
    spec = MASTER_IMPORTERS[key].spec
    buf = generate_template_workbook(spec)
    wb = load_workbook(buf)
    for sheet_spec in spec.sheets:
        ws = wb[sheet_spec.name]
        ws.delete_rows(2, ws.max_row)
        for row in sheet_rows.get(sheet_spec.name, []):
            ws.append(row)
    out = BytesIO()
    wb.save(out)
    out.name = f"{key}.xlsx"
    out.seek(0)
    return out


def _make_role(code, *permission_codes):
    role = Role.objects.create(code=code, name=code.title())
    for perm_code in permission_codes:
        perm, _ = Permission.objects.get_or_create(code=perm_code, defaults={"name": perm_code})
        role.permissions.add(perm)
    return role


@pytest.mark.django_db
def test_import_personnel_and_reject_duplicate():
    buf = _make_workbook(
        "personnel",
        {
            "personnel": [
                ["P-01", "Budi", "ORGANIK", "Tech", "0812", "YES"],
                ["P-02", "Sari", "TAD", "Helper", "", "NO"],
            ]
        },
    )
    result, batch = import_master_workbook("personnel", buf)
    assert result.ok is True
    assert batch.total_rows == 2
    assert Personnel.objects.count() == 2

    dup_buf = _make_workbook(
        "personnel",
        {"personnel": [["P-01", "Clone", "ORGANIK", "", "", "YES"]]},
    )
    dup_result, dup_batch = import_master_workbook("personnel", dup_buf)
    assert dup_result.ok is False
    assert dup_batch.error_count == 1
    assert Personnel.objects.count() == 2


@pytest.mark.django_db
def test_import_shift_validates_midnight_and_order():
    buf = _make_workbook(
        "shift",
        {
            "shift": [
                ["S1", "Shift 1", "06:00", "15:00", "NO", 1],
                ["S3", "Shift 3", "22:00", "07:00", "YES", 3],
            ]
        },
    )
    result, _batch = import_master_workbook("shift", buf)
    assert result.ok is True
    assert Shift.objects.count() == 2

    bad_buf = _make_workbook(
        "shift",
        {"shift": [["S2", "Shift 2", "14:00", "10:00", "NO", 2]]},
    )
    bad_result, _ = import_master_workbook("shift", bad_buf)
    assert bad_result.ok is False
    assert any(err.column == "end_time" for err in bad_result.errors)


@pytest.mark.django_db
def test_import_floc_hierarchy_and_cycle_rejection():
    buf = _make_workbook(
        "floc",
        {
            "floc": [
                ["FL-P", "Plant", "", "YES"],
                ["FL-C", "Pump Room", "FL-P", "YES"],
            ]
        },
    )
    result, _ = import_master_workbook("floc", buf)
    assert result.ok is True
    assert FunctionalLocation.objects.get(code="FL-C").parent.code == "FL-P"

    cycle_buf = _make_workbook(
        "floc",
        {
            "floc": [
                ["FL-1", "One", "FL-2", "YES"],
                ["FL-2", "Two", "FL-1", "YES"],
            ]
        },
    )
    cycle_result, _ = import_master_workbook("floc", cycle_buf)
    assert cycle_result.ok is False
    assert not FunctionalLocation.objects.filter(code="FL-1").exists()


@pytest.mark.django_db
def test_import_equipment_material_tool_and_template_three_sheets():
    FunctionalLocation.objects.create(code="FL-01", name="Hall")
    eq_buf = _make_workbook(
        "equipment",
        {"equipment": [["EQ-01", "Pump", "HVAC", "FL-01", "YES"]]},
    )
    assert import_master_workbook("equipment", eq_buf)[0].ok is True

    mat_buf = _make_workbook(
        "material",
        {"material": [["MAT-01", "Grease", "kg", "YES"]]},
    )
    assert import_master_workbook("material", mat_buf)[0].ok is True

    tool_buf = _make_workbook(
        "tool",
        {"tool": [["TL-01", "Wrench", "unit", "YES"]]},
    )
    assert import_master_workbook("tool", tool_buf)[0].ok is True

    tpl_buf = _make_workbook(
        "template",
        {
            "template": [["TPL-01", "Pump PM", "Lubricate", "EQ-01", "FL-01"]],
            "template_material": [["TPL-01", "MAT-01", 2.5]],
            "template_tool": [["TPL-01", "TL-01", 1]],
        },
    )
    tpl_result, _ = import_master_workbook("template", tpl_buf)
    assert tpl_result.ok is True
    assert tpl_result.counts == {"template": 1, "template_material": 1, "template_tool": 1}
    assert JobTemplate.objects.count() == 1
    assert JobTemplateMaterial.objects.get().qty == Decimal("2.50")
    assert JobTemplateTool.objects.get().qty == Decimal("1.00")


@pytest.mark.django_db
def test_import_template_rejects_bad_qty_atomically():
    Material.objects.create(code="MAT-01", name="Grease", unit="kg")
    tpl_buf = _make_workbook(
        "template",
        {
            "template": [["TPL-BAD", "Bad", "", "", ""]],
            "template_material": [["TPL-BAD", "MAT-01", 0]],
            "template_tool": [],
        },
    )
    result, _ = import_master_workbook("template", tpl_buf)
    assert result.ok is False
    assert not JobTemplate.objects.filter(code="TPL-BAD").exists()


@pytest.mark.django_db
def test_export_master_sanitizes_formula_injection():
    Personnel.objects.create(code="P-01", name="=HACK()", type="ORGANIK")
    Shift.objects.create(
        code="S1",
        name="Shift 1",
        start_time=time(6, 0),
        end_time=time(15, 0),
        order=1,
    )
    floc = FunctionalLocation.objects.create(code="FL-01", name="Station")
    eq = Equipment.objects.create(code="EQ-01", name="Pump", default_location=floc)
    mat = Material.objects.create(code="MAT-01", name="Oil", unit="liter")
    tool = Tool.objects.create(code="TL-01", name="Wrench", unit="unit")
    tpl = JobTemplate.objects.create(
        code="TPL-01",
        name="PM",
        default_equipment=eq,
        default_location=floc,
    )
    JobTemplateMaterial.objects.create(template=tpl, material=mat, qty=Decimal("2"))
    JobTemplateTool.objects.create(template=tpl, tool=tool, qty=Decimal("1"))

    wb_p = load_workbook(export_master_workbook("personnel"))
    assert wb_p["personnel"].cell(row=2, column=2).value == "'=HACK()"

    wb_t = load_workbook(export_master_workbook("template"))
    assert set(wb_t.sheetnames) == {"template", "template_material", "template_tool"}
    assert wb_t["template"].cell(row=2, column=1).value == "TPL-01"
    assert wb_t["template_material"].cell(row=2, column=3).value == 2


@pytest.mark.django_db
def test_master_import_and_export_views_permissions(client):
    viewer = User.objects.create_user(
        username="exp-viewer",
        password="S3cretPass!",
        role=_make_role("exp-viewer", "master.view"),
    )
    importer = User.objects.create_user(
        username="exp-importer",
        password="S3cretPass!",
        role=_make_role("exp-importer", "master.view", "master.import"),
    )

    client.force_login(viewer)
    assert client.get(reverse("master_import")).status_code == 403
    assert client.get(reverse("master_export", args=["material"])).status_code == 200

    client.force_login(importer)
    assert client.get(reverse("master_import")).status_code == 200
    assert client.get(reverse("master_template_download", args=["material"])).status_code == 200


@pytest.mark.django_db
def test_master_import_upload_view_success_and_failure(client):
    importer = User.objects.create_user(
        username="upload-importer",
        password="S3cretPass!",
        role=_make_role("upload-importer", "master.view", "master.import"),
    )
    client.force_login(importer)

    # Missing file redirects back to hub.
    empty_resp = client.post(reverse("master_import_upload", args=["material"]))
    assert empty_resp.status_code == 302
    assert reverse("master_import") in empty_resp["Location"]

    # Valid upload commits and redirects to batch detail.
    good_buf = _make_workbook(
        "material",
        {"material": [["MAT-U1", "Tape", "roll", "YES"]]},
    )
    good_resp = client.post(
        reverse("master_import_upload", args=["material"]),
        {"file": good_buf},
    )
    assert good_resp.status_code == 302
    assert Material.objects.filter(code="MAT-U1").exists()

    # Invalid upload redirects to batch detail and saves nothing new.
    bad_buf = _make_workbook(
        "material",
        {"material": [["MAT-U1", "Dup", "roll", "YES"]]},
    )
    bad_resp = client.post(
        reverse("master_import_upload", args=["material"]),
        {"file": bad_buf},
    )
    assert bad_resp.status_code == 302
    assert Material.objects.filter(code="MAT-U1").count() == 1


@pytest.mark.django_db
def test_export_all_remaining_master_keys():
    Shift.objects.create(
        code="S1", name="Shift 1", start_time=time(6, 0), end_time=time(15, 0), order=1
    )
    floc = FunctionalLocation.objects.create(code="FL-X", name="Area")
    Equipment.objects.create(code="EQ-X", name="Fan", default_location=floc)
    Material.objects.create(code="M-X", name="Cable", unit="m")
    Tool.objects.create(code="T-X", name="Pliers", unit="pcs")

    for key in ("shift", "floc", "equipment", "material", "tool"):
        wb = load_workbook(export_master_workbook(key))
        assert key in wb.sheetnames
        assert wb[key].max_row >= 2
