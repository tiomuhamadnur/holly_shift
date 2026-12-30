"""Tests for the job template master (P2-T08)."""
from decimal import Decimal

import pytest
from django.urls import reverse

from apps.accounts.models import Permission, Role, User
from apps.audit.models import AuditLog
from apps.master.models import (
    Equipment,
    FunctionalLocation,
    JobTemplate,
    JobTemplateMaterial,
    JobTemplateTool,
    Material,
    Tool,
)


def make_role(code, *permission_codes):
    role = Role.objects.create(code=code, name=code.title())
    for permission_code in permission_codes:
        permission, _ = Permission.objects.get_or_create(
            code=permission_code, defaults={"name": permission_code}
        )
        role.permissions.add(permission)
    return role


@pytest.fixture
def viewer(db):
    return User.objects.create_user(
        username="tpl-viewer",
        password="S3cretPass!",
        role=make_role("tpl-viewer", "master.view"),
    )


@pytest.fixture
def manager(db):
    return User.objects.create_user(
        username="tpl-manager",
        password="S3cretPass!",
        role=make_role("tpl-manager", "master.view", "master.manage"),
    )


def formset_mgmt(prefix, total=1, initial=0):
    return {
        f"{prefix}-TOTAL_FORMS": str(total),
        f"{prefix}-INITIAL_FORMS": str(initial),
        f"{prefix}-MIN_NUM_FORMS": "0",
        f"{prefix}-MAX_NUM_FORMS": "1000",
    }


@pytest.mark.django_db
def test_list_requires_login(client):
    response = client.get(reverse("job_template_list"))

    assert response.status_code == 302
    assert reverse("login") in response["Location"]


@pytest.mark.django_db
def test_list_denies_without_permission(client):
    user = User.objects.create_user(username="plain-tpl", password="S3cretPass!")
    client.force_login(user)

    response = client.get(reverse("job_template_list"))

    assert response.status_code == 403


@pytest.mark.django_db
def test_create_template_with_materials_and_tools_and_audit(client, manager):
    floc = FunctionalLocation.objects.create(code="FL-01", name="Station")
    eq = Equipment.objects.create(code="EQ-01", name="Pump", default_location=floc)
    mat = Material.objects.create(code="MAT-01", name="Grease", unit="kg")
    tool = Tool.objects.create(code="TL-01", name="Wrench", unit="unit")
    client.force_login(manager)

    payload = {
        "code": "TPL-001",
        "name": "Monthly Pump PM",
        "description": "Lubricate and inspect bearings.",
        "default_equipment": eq.pk,
        "default_location": floc.pk,
        "is_active": "on",
        **formset_mgmt("materials", total=1, initial=0),
        "materials-0-material": mat.pk,
        "materials-0-qty": "2.50",
        **formset_mgmt("tools", total=1, initial=0),
        "tools-0-tool": tool.pk,
        "tools-0-qty": "1.00",
    }
    response = client.post(reverse("job_template_create"), payload)

    assert response.status_code == 302
    template = JobTemplate.objects.get(code="TPL-001")
    assert template.default_equipment == eq
    assert template.default_location == floc
    assert JobTemplateMaterial.objects.get(template=template).qty == Decimal("2.50")
    assert JobTemplateTool.objects.get(template=template).qty == Decimal("1.00")
    log = AuditLog.objects.get(
        entity="JobTemplate",
        entity_id=str(template.pk),
        action=AuditLog.Action.CREATE,
    )
    assert log.after["code"] == "TPL-001"
    assert len(log.after["materials"]) == 1
    assert len(log.after["tools"]) == 1


@pytest.mark.django_db
def test_create_rejects_non_positive_qty(client, manager):
    mat = Material.objects.create(code="MAT-02", name="Oil", unit="liter")
    client.force_login(manager)

    payload = {
        "code": "TPL-BAD",
        "name": "Bad Qty",
        "description": "",
        "is_active": "on",
        **formset_mgmt("materials", total=1, initial=0),
        "materials-0-material": mat.pk,
        "materials-0-qty": "0",
        **formset_mgmt("tools", total=0, initial=0),
    }
    response = client.post(reverse("job_template_create"), payload)

    assert response.status_code == 200
    assert not JobTemplate.objects.filter(code="TPL-BAD").exists()


@pytest.mark.django_db
def test_list_shows_counts_and_search(client, viewer):
    template = JobTemplate.objects.create(code="TPL-10", name="Panel Check")
    mat = Material.objects.create(code="MAT-10", name="Fuse", unit="pcs")
    JobTemplateMaterial.objects.create(template=template, material=mat, qty=Decimal("3"))
    JobTemplate.objects.create(code="TPL-20", name="Door Check")
    client.force_login(viewer)

    response = client.get(reverse("job_template_list"), {"q": "panel"})

    assert response.status_code == 200
    items = list(response.context["template_list"])
    assert len(items) == 1
    assert items[0].code == "TPL-10"
    assert items[0].material_count == 1
    assert items[0].tool_count == 0


@pytest.mark.django_db
def test_toggle_deactivates_and_audits(client, manager):
    template = JobTemplate.objects.create(code="TPL-30", name="Filter Swap")
    client.force_login(manager)

    response = client.post(reverse("job_template_toggle_active", args=[template.pk]))

    assert response.status_code == 302
    template.refresh_from_db()
    assert template.is_active is False
    log = AuditLog.objects.get(
        entity="JobTemplate",
        entity_id=str(template.pk),
        action=AuditLog.Action.UPDATE,
    )
    assert log.before == {"is_active": True}
    assert log.after == {"is_active": False}
