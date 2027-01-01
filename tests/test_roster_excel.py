"""Tests for roster Excel template, atomic import, safe export, and permissions (P3-T06)."""
from datetime import date
from io import BytesIO

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from openpyxl import load_workbook

from apps.accounts.models import Permission, Role, User
from apps.audit.models import AuditLog
from apps.importer.models import ImportBatch
from apps.master.models import Personnel
from apps.roster.excel import (
    export_roster_xlsx,
    generate_roster_template,
    import_roster_xlsx,
)
from apps.roster.models import RosterEntry

pytestmark = pytest.mark.django_db


def _make_user(username: str, *perm_codes: str) -> User:
    role = Role.objects.create(code=f"role-{username}", name=f"Role-{username}")
    for code in perm_codes:
        perm, _ = Permission.objects.get_or_create(
            code=code, defaults={"name": code, "module": code.split(".")[0]}
        )
        role.permissions.add(perm)
    return User.objects.create_user(
        username=username,
        email=f"{username}@example.com",
        password="TestPassword123!",
        role=role,
    )


def _make_workbook_bytes(rows: list[list], *, version: str = "v1") -> BytesIO:
    stream = generate_roster_template()
    wb = load_workbook(stream)
    wb["Petunjuk"]["B2"] = version
    ws = wb["roster"]
    if ws.max_row >= 2:
        ws.delete_rows(2, ws.max_row - 1)
    for row in rows:
        ws.append(row)
    out = BytesIO()
    wb.save(out)
    out.seek(0)
    out.name = "roster-test.xlsx"
    return out


class TestRosterExcel:
    def test_template_structure(self):
        stream = generate_roster_template()
        wb = load_workbook(stream)
        assert "Petunjuk" in wb.sheetnames
        assert "roster" in wb.sheetnames
        assert wb["Petunjuk"]["B2"].value == "v1"
        headers = [cell.value for cell in wb["roster"][1]]
        assert headers == [
            "personnel_code*",
            "week_start*",
            "mon*",
            "tue*",
            "wed*",
            "thu*",
            "fri*",
            "sat*",
            "sun*",
        ]

    def test_import_creates_and_updates_with_audit_and_batch(self):
        actor = _make_user("imp1", "roster.import", "roster.view")
        p1 = Personnel.objects.create(code="P100", name="Siti", is_active=True)
        RosterEntry.objects.create(personnel=p1, date=date(2027, 1, 11), shift="S3", version=1)

        buf = _make_workbook_bytes(
            [["P100", "2027-01-11", "S1", "S1", "S2", "S2", "S3", "OFF", "OFF"]]
        )
        result, batch = import_roster_xlsx(buf, actor)
        assert result.ok is True
        assert result.committed is True
        assert batch.status == ImportBatch.Status.SUCCESS
        assert result.counts["roster_rows"] == 1

        mon = RosterEntry.objects.get(personnel=p1, date=date(2027, 1, 11))
        assert mon.shift == "S1"
        assert mon.version == 2
        assert AuditLog.objects.filter(action="roster.update", entity_id=str(mon.pk)).exists()
        assert RosterEntry.objects.filter(personnel=p1).count() == 7

    def test_import_rejects_atomically_on_domain_errors(self):
        actor = _make_user("imp2", "roster.import")
        Personnel.objects.create(code="P200", name="Budi", is_active=True)
        Personnel.objects.create(code="P201", name="OffStaff", is_active=False)

        # Mix one valid row with domain-error rows -> nothing saved!
        buf = _make_workbook_bytes(
            [
                ["P200", "2027-01-11", "S1", "S1", "S1", "S1", "S1", "OFF", "OFF"],
                ["P200", "2027-01-12", "S1", "S1", "S1", "S1", "S1", "OFF", "OFF"],  # not Monday
                ["UNKNOWN", "2027-01-11", "S1", "S1", "S1", "S1", "S1", "OFF", "OFF"],
                ["P201", "2027-01-11", "S1", "S1", "S1", "S1", "S1", "OFF", "OFF"],  # inactive
                ["P200", "2027-01-11", "S2", "S1", "S1", "S1", "S1", "OFF", "OFF"],  # duplicate
            ]
        )
        result, batch = import_roster_xlsx(buf, actor)
        assert result.ok is False
        assert result.committed is False
        assert batch.status == ImportBatch.Status.FAILED
        assert RosterEntry.objects.count() == 0
        reasons = " | ".join(err.reason for err in result.errors)
        assert "Monday" in reasons
        assert "Unknown personnel" in reasons
        assert "inactive" in reasons
        assert "Duplicate" in reasons

        # Invalid shift choice is rejected by sheet-level choice validation
        bad_shift_buf = _make_workbook_bytes(
            [["P200", "2027-01-11", "BAD", "S1", "S1", "S1", "S1", "OFF", "OFF"]]
        )
        bad_result, bad_batch = import_roster_xlsx(bad_shift_buf, actor)
        assert bad_result.ok is False
        assert bad_batch.status == ImportBatch.Status.FAILED
        assert RosterEntry.objects.count() == 0
        assert any("S1, S2, S3, OH, OFF" in err.reason for err in bad_result.errors)

    def test_import_rejects_wrong_template_version(self):
        actor = _make_user("imp3", "roster.import")
        Personnel.objects.create(code="P300", name="Cici", is_active=True)
        buf = _make_workbook_bytes(
            [["P300", "2027-01-11", "S1", "S1", "S1", "S1", "S1", "OFF", "OFF"]],
            version="v99",
        )
        result, batch = import_roster_xlsx(buf, actor)
        assert result.ok is False
        assert batch.status == ImportBatch.Status.FAILED
        assert RosterEntry.objects.count() == 0

    def test_export_sanitizes_formula_injection_and_snaps_monday(self):
        p = Personnel.objects.create(code="=CMD|'/C calc'!A0", name="Evil", is_active=True)
        RosterEntry.objects.create(personnel=p, date=date(2027, 1, 11), shift="S2")

        # Pass Wednesday -> snaps to Monday 2027-01-11
        stream = export_roster_xlsx(date(2027, 1, 13))
        wb = load_workbook(stream)
        ws = wb["roster"]
        rows = list(ws.iter_rows(values_only=True))
        assert rows[0] == (
            "personnel_code",
            "week_start",
            "mon",
            "tue",
            "wed",
            "thu",
            "fri",
            "sat",
            "sun",
        )
        assert rows[1][0].startswith("'")
        assert rows[1][1] == "2027-01-11"
        assert rows[1][2] == "S2"
        assert rows[1][3] == "OFF"

    def test_import_export_views_and_permissions(self, client):
        Personnel.objects.create(code="P400", name="Dewi", is_active=True)
        viewer = _make_user("viewer_imp", "roster.view")
        importer = _make_user("importer1", "roster.import", "roster.view")

        # Anonymous redirected
        assert client.get(reverse("roster_import")).status_code == 302
        assert client.get(reverse("roster_export")).status_code == 302

        # Viewer can export, cannot import
        client.force_login(viewer)
        assert client.get(reverse("roster_export")).status_code == 200
        assert client.get(reverse("roster_import")).status_code == 403
        assert client.get(reverse("roster_import_template")).status_code == 403

        # Importer can download template and upload valid file
        client.force_login(importer)
        tpl_res = client.get(reverse("roster_import_template"))
        assert tpl_res.status_code == 200
        assert "roster-template-v1.xlsx" in tpl_res["Content-Disposition"]

        buf = _make_workbook_bytes(
            [["P400", "2027-01-11", "S1", "S1", "S2", "S2", "S3", "OFF", "OFF"]]
        )
        upload = SimpleUploadedFile(
            "roster.xlsx",
            buf.getvalue(),
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        res = client.post(reverse("roster_import"), {"file": upload})
        assert res.status_code == 200
        assert RosterEntry.objects.count() == 7
