"""Tests for the material master (P2-T06)."""
import pytest
from django.urls import reverse

from apps.accounts.models import Permission, Role, User
from apps.audit.models import AuditLog
from apps.master.models import Material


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
        username="mat-viewer",
        password="S3cretPass!",
        role=make_role("mat-viewer", "master.view"),
    )


@pytest.fixture
def manager(db):
    return User.objects.create_user(
        username="mat-manager",
        password="S3cretPass!",
        role=make_role("mat-manager", "master.view", "master.manage"),
    )


def make_material(**kwargs):
    defaults = {"code": "MAT-001", "name": "Grease", "unit": "kg"}
    defaults.update(kwargs)
    return Material.objects.create(**defaults)


@pytest.mark.django_db
def test_list_requires_login(client):
    response = client.get(reverse("material_list"))

    assert response.status_code == 302
    assert reverse("login") in response["Location"]


@pytest.mark.django_db
def test_list_denies_without_permission(client):
    user = User.objects.create_user(username="plain-mat", password="S3cretPass!")
    client.force_login(user)

    response = client.get(reverse("material_list"))

    assert response.status_code == 403


@pytest.mark.django_db
def test_list_and_search(client, viewer):
    make_material(code="MAT-A", name="Bearing Oil", unit="liter")
    make_material(code="MAT-B", name="Bolt M8", unit="pcs")
    client.force_login(viewer)

    response = client.get(reverse("material_list"), {"q": "liter"})

    assert response.status_code == 200
    assert [m.code for m in response.context["material_list"]] == ["MAT-A"]


@pytest.mark.django_db
def test_create_requires_manage_permission(client, viewer):
    client.force_login(viewer)

    response = client.get(reverse("material_create"))

    assert response.status_code == 403


@pytest.mark.django_db
def test_create_material_and_audit(client, manager):
    client.force_login(manager)

    response = client.post(
        reverse("material_create"),
        {"code": "MAT-100", "name": "Filter Element", "unit": "pcs", "is_active": "on"},
    )

    assert response.status_code == 302
    material = Material.objects.get(code="MAT-100")
    assert material.unit == "pcs"
    log = AuditLog.objects.get(
        entity="Material",
        entity_id=str(material.pk),
        action=AuditLog.Action.CREATE,
    )
    assert log.after["code"] == "MAT-100"
    assert log.after["unit"] == "pcs"


@pytest.mark.django_db
def test_create_rejects_duplicate_code(client, manager):
    make_material(code="MAT-DUP")
    client.force_login(manager)

    response = client.post(
        reverse("material_create"),
        {"code": "MAT-DUP", "name": "Duplicate", "unit": "pcs", "is_active": "on"},
    )

    assert response.status_code == 200
    assert Material.objects.filter(code="MAT-DUP").count() == 1
    assert response.context["form"].errors["code"]


@pytest.mark.django_db
def test_update_material_and_audit(client, manager):
    material = make_material(name="Old Grease", unit="kg")
    client.force_login(manager)

    response = client.post(
        reverse("material_update", args=[material.pk]),
        {"code": "MAT-001", "name": "Synthetic Grease", "unit": "tube", "is_active": "on"},
    )

    assert response.status_code == 302
    material.refresh_from_db()
    assert material.name == "Synthetic Grease"
    assert material.unit == "tube"
    log = AuditLog.objects.get(
        entity="Material",
        entity_id=str(material.pk),
        action=AuditLog.Action.UPDATE,
    )
    assert log.before["unit"] == "kg"
    assert log.after["unit"] == "tube"


@pytest.mark.django_db
def test_toggle_deactivates_and_audits(client, manager):
    material = make_material()
    client.force_login(manager)

    response = client.post(reverse("material_toggle_active", args=[material.pk]))

    assert response.status_code == 302
    material.refresh_from_db()
    assert material.is_active is False
    log = AuditLog.objects.get(
        entity="Material",
        entity_id=str(material.pk),
        action=AuditLog.Action.UPDATE,
    )
    assert log.before == {"is_active": True}
    assert log.after == {"is_active": False}
