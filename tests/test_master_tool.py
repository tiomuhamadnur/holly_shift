"""Tests for the tools master (P2-T07)."""
import pytest
from django.urls import reverse

from apps.accounts.models import Permission, Role, User
from apps.audit.models import AuditLog
from apps.master.models import Tool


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
        username="tool-viewer",
        password="S3cretPass!",
        role=make_role("tool-viewer", "master.view"),
    )


@pytest.fixture
def manager(db):
    return User.objects.create_user(
        username="tool-manager",
        password="S3cretPass!",
        role=make_role("tool-manager", "master.view", "master.manage"),
    )


def make_tool(**kwargs):
    defaults = {"code": "TL-001", "name": "Torque Wrench", "unit": "unit"}
    defaults.update(kwargs)
    return Tool.objects.create(**defaults)


@pytest.mark.django_db
def test_list_requires_login(client):
    response = client.get(reverse("tool_list"))

    assert response.status_code == 302
    assert reverse("login") in response["Location"]


@pytest.mark.django_db
def test_list_denies_without_permission(client):
    user = User.objects.create_user(username="plain-tool", password="S3cretPass!")
    client.force_login(user)

    response = client.get(reverse("tool_list"))

    assert response.status_code == 403


@pytest.mark.django_db
def test_list_and_search(client, viewer):
    make_tool(code="TL-A", name="Multimeter", unit="set")
    make_tool(code="TL-B", name="Screwdriver", unit="pcs")
    client.force_login(viewer)

    response = client.get(reverse("tool_list"), {"q": "multi"})

    assert response.status_code == 200
    assert [t.code for t in response.context["tool_list"]] == ["TL-A"]


@pytest.mark.django_db
def test_create_requires_manage_permission(client, viewer):
    client.force_login(viewer)

    response = client.get(reverse("tool_create"))

    assert response.status_code == 403


@pytest.mark.django_db
def test_create_tool_and_audit(client, manager):
    client.force_login(manager)

    response = client.post(
        reverse("tool_create"),
        {"code": "TL-100", "name": "Thermal Camera", "unit": "unit", "is_active": "on"},
    )

    assert response.status_code == 302
    tool = Tool.objects.get(code="TL-100")
    assert tool.unit == "unit"
    log = AuditLog.objects.get(
        entity="Tool",
        entity_id=str(tool.pk),
        action=AuditLog.Action.CREATE,
    )
    assert log.after["code"] == "TL-100"
    assert log.after["unit"] == "unit"


@pytest.mark.django_db
def test_create_rejects_duplicate_code(client, manager):
    make_tool(code="TL-DUP")
    client.force_login(manager)

    response = client.post(
        reverse("tool_create"),
        {"code": "TL-DUP", "name": "Duplicate", "unit": "unit", "is_active": "on"},
    )

    assert response.status_code == 200
    assert Tool.objects.filter(code="TL-DUP").count() == 1
    assert response.context["form"].errors["code"]


@pytest.mark.django_db
def test_update_tool_and_audit(client, manager):
    tool = make_tool(name="Old Wrench", unit="pcs")
    client.force_login(manager)

    response = client.post(
        reverse("tool_update", args=[tool.pk]),
        {"code": "TL-001", "name": "Digital Torque Wrench", "unit": "set", "is_active": "on"},
    )

    assert response.status_code == 302
    tool.refresh_from_db()
    assert tool.name == "Digital Torque Wrench"
    assert tool.unit == "set"
    log = AuditLog.objects.get(
        entity="Tool",
        entity_id=str(tool.pk),
        action=AuditLog.Action.UPDATE,
    )
    assert log.before["unit"] == "pcs"
    assert log.after["unit"] == "set"


@pytest.mark.django_db
def test_toggle_deactivates_and_audits(client, manager):
    tool = make_tool()
    client.force_login(manager)

    response = client.post(reverse("tool_toggle_active", args=[tool.pk]))

    assert response.status_code == 302
    tool.refresh_from_db()
    assert tool.is_active is False
    log = AuditLog.objects.get(
        entity="Tool",
        entity_id=str(tool.pk),
        action=AuditLog.Action.UPDATE,
    )
    assert log.before == {"is_active": True}
    assert log.after == {"is_active": False}
