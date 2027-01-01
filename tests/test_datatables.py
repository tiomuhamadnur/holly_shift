"""Server-side DataTables endpoint tests (RUI-T08)."""
from datetime import date, time

import pytest
from django.urls import reverse

from apps.accounts.models import Permission, Role, User
from apps.audit.models import AuditLog
from apps.jobs.models import Job
from apps.master.models import Equipment, Shift

pytestmark = pytest.mark.django_db


def _user(username, *codes):
    role = Role.objects.create(code=f"role-{username}", name=f"Role {username}")
    for code in codes:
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


def test_master_datatables_returns_paginated_json_rows(client):
    Equipment.objects.create(code="EQ-01", name="Pump Alpha")
    Equipment.objects.create(code="EQ-02", name="Pump Beta")
    Equipment.objects.create(code="EQ-03", name="Generator")
    client.force_login(_user("dtmaster", "master.view"))

    response = client.get(
        reverse("equipment_list"),
        {
            "datatables": "1",
            "draw": "3",
            "start": "0",
            "length": "1",
            "search[value]": "Pump",
            "order[0][column]": "0",
            "order[0][dir]": "desc",
        },
    )

    assert response.status_code == 200
    assert response["Content-Type"].startswith("application/json")
    payload = response.json()
    assert payload["draw"] == 3
    assert payload["recordsTotal"] == 3
    assert payload["recordsFiltered"] == 2
    assert len(payload["data"]) == 1
    assert "<td" in payload["data"][0]
    assert "Pump" in payload["data"][0]


def test_master_datatables_requires_permission(client):
    client.force_login(_user("dtnoperm"))
    response = client.get(reverse("equipment_list"), {"datatables": "1"})
    assert response.status_code == 403


def test_audit_datatables_uses_existing_filters(client):
    actor = _user("dtaudit", "audit.view")
    AuditLog.objects.create(user=actor, action="login", entity="User", before={}, after={})
    AuditLog.objects.create(user=actor, action="status", entity="Job", before={}, after={})
    client.force_login(actor)

    response = client.get(
        reverse("auditlog_list"),
        {"datatables": "1", "search[value]": "status", "length": "10"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["recordsTotal"] == AuditLog.objects.count()
    assert payload["recordsFiltered"] == 1
    assert len(payload["data"]) == 1
    assert "Status change" in payload["data"][0]


def test_job_search_datatables_returns_filtered_rows(client):
    shift = Shift.objects.create(
        code="S1",
        name="Shift 1",
        start_time=time(6, 0),
        end_time=time(15, 0),
        spans_midnight=False,
        order=1,
    )
    Job.objects.create(
        number="JOB-001", title="Inspect pump", work_date=date(2027, 2, 1), shift=shift
    )
    Job.objects.create(
        number="JOB-002", title="Replace valve", work_date=date(2027, 2, 1), shift=shift
    )
    client.force_login(_user("dtjobs", "job.view"))

    response = client.get(
        reverse("job_search"),
        {"datatables": "1", "search[value]": "pump", "length": "10"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["recordsTotal"] == 2
    assert payload["recordsFiltered"] == 1
    assert len(payload["data"]) == 1
    assert "Inspect pump" in payload["data"][0]


def test_datatable_assets_are_self_hosted(client):
    client.force_login(_user("dtassets", "master.view"))
    response = client.get(reverse("equipment_list"))
    html = response.content.decode()
    assert "vendor/jquery-3.7.1.min.js" in html
    assert "vendor/dataTables-2.3.4.min.js" in html
    assert "vendor/dataTables.responsive-3.0.6.min.js" in html
    assert "cdn.datatables.net" not in html
    assert "code.jquery.com" not in html


def test_datatable_row_parser_wraps_tr_in_table_body():
    from pathlib import Path

    script = Path("static/js/datatables.js").read_text(encoding="utf-8")
    assert "<table><tbody>${rowHtml}</tbody></table>" in script
