"""Tests for the equipment master (P2-T05)."""
import pytest
from django.urls import reverse

from apps.accounts.models import Permission, Role, User
from apps.audit.models import AuditLog
from apps.master.models import Equipment, FunctionalLocation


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
        username="eq-viewer",
        password="S3cretPass!",
        role=make_role("eq-viewer", "master.view"),
    )


@pytest.fixture
def manager(db):
    return User.objects.create_user(
        username="eq-manager",
        password="S3cretPass!",
        role=make_role("eq-manager", "master.view", "master.manage"),
    )


def make_equipment(**kwargs):
    defaults = {"code": "EQ-001", "name": "Chiller Pump"}
    defaults.update(kwargs)
    return Equipment.objects.create(**defaults)


@pytest.mark.django_db
def test_list_requires_login(client):
    response = client.get(reverse("equipment_list"))

    assert response.status_code == 302
    assert reverse("login") in response["Location"]


@pytest.mark.django_db
def test_list_denies_without_permission(client):
    user = User.objects.create_user(username="plain-eq", password="S3cretPass!")
    client.force_login(user)

    response = client.get(reverse("equipment_list"))

    assert response.status_code == 403


@pytest.mark.django_db
def test_list_shows_default_location(client, viewer):
    floc = FunctionalLocation.objects.create(code="FL-01", name="Station Hall")
    make_equipment(
        code="EQ-010",
        name="AHU Unit",
        category="HVAC",
        default_location=floc,
    )
    client.force_login(viewer)

    response = client.get(reverse("equipment_list"))

    assert response.status_code == 200
    assert b"EQ-010" in response.content
    assert b"AHU Unit" in response.content
    assert b"HVAC" in response.content
    assert b"FL-01" in response.content


@pytest.mark.django_db
def test_list_exposes_page_heading(client, viewer):
    client.force_login(viewer)

    response = client.get(reverse("equipment_list"))

    assert response.status_code == 200
    assert str(response.context["page_title"]) == "Equipment"
    assert response.context["page_description"]


@pytest.mark.django_db
def test_search_matches_category_and_location(client, viewer):
    floc = FunctionalLocation.objects.create(code="FL-02", name="Tunnel North")
    make_equipment(code="EQ-A", name="Fan 1", category="Ventilation", default_location=floc)
    make_equipment(code="EQ-B", name="Panel 1", category="Electrical")
    client.force_login(viewer)

    by_category = client.get(reverse("equipment_list"), {"q": "ventilation"})
    assert [eq.code for eq in by_category.context["equipment_list"]] == ["EQ-A"]

    by_location = client.get(reverse("equipment_list"), {"q": "tunnel"})
    assert [eq.code for eq in by_location.context["equipment_list"]] == ["EQ-A"]


@pytest.mark.django_db
def test_create_requires_manage_permission(client, viewer):
    client.force_login(viewer)

    response = client.get(reverse("equipment_create"))

    assert response.status_code == 403


@pytest.mark.django_db
def test_create_equipment_with_optional_fields_and_audit(client, manager):
    floc = FunctionalLocation.objects.create(code="FL-03", name="Depot")
    client.force_login(manager)

    response = client.post(
        reverse("equipment_create"),
        {
            "code": "EQ-100",
            "name": "Compressor",
            "category": "Mechanical",
            "default_location": floc.pk,
            "is_active": "on",
        },
    )

    assert response.status_code == 302
    equipment = Equipment.objects.get(code="EQ-100")
    assert equipment.category == "Mechanical"
    assert equipment.default_location == floc
    log = AuditLog.objects.get(
        entity="Equipment",
        entity_id=str(equipment.pk),
        action=AuditLog.Action.CREATE,
    )
    assert log.after["code"] == "EQ-100"
    assert log.after["default_location_id"] == floc.pk


@pytest.mark.django_db
def test_create_equipment_without_optional_fields(client, manager):
    client.force_login(manager)

    response = client.post(
        reverse("equipment_create"),
        {"code": "EQ-101", "name": "Portable Pump", "is_active": "on"},
    )

    assert response.status_code == 302
    equipment = Equipment.objects.get(code="EQ-101")
    assert equipment.category == ""
    assert equipment.default_location is None


@pytest.mark.django_db
def test_create_rejects_duplicate_code(client, manager):
    make_equipment(code="EQ-DUP")
    client.force_login(manager)

    response = client.post(
        reverse("equipment_create"),
        {"code": "EQ-DUP", "name": "Duplicate", "is_active": "on"},
    )

    assert response.status_code == 200
    assert Equipment.objects.filter(code="EQ-DUP").count() == 1
    assert response.context["form"].errors["code"]


@pytest.mark.django_db
def test_update_equipment_and_audit(client, manager):
    equipment = make_equipment(name="Old Pump", category="Old")
    client.force_login(manager)

    response = client.post(
        reverse("equipment_update", args=[equipment.pk]),
        {
            "code": "EQ-001",
            "name": "New Pump",
            "category": "Hydraulic",
            "default_location": "",
            "is_active": "on",
        },
    )

    assert response.status_code == 302
    equipment.refresh_from_db()
    assert equipment.name == "New Pump"
    assert equipment.category == "Hydraulic"
    log = AuditLog.objects.get(
        entity="Equipment",
        entity_id=str(equipment.pk),
        action=AuditLog.Action.UPDATE,
    )
    assert log.before["name"] == "Old Pump"
    assert log.after["name"] == "New Pump"


@pytest.mark.django_db
def test_toggle_deactivates_and_audits(client, manager):
    equipment = make_equipment()
    client.force_login(manager)

    response = client.post(reverse("equipment_toggle_active", args=[equipment.pk]))

    assert response.status_code == 302
    equipment.refresh_from_db()
    assert equipment.is_active is False
    log = AuditLog.objects.get(
        entity="Equipment",
        entity_id=str(equipment.pk),
        action=AuditLog.Action.UPDATE,
    )
    assert log.before == {"is_active": True}
    assert log.after == {"is_active": False}


@pytest.mark.django_db
def test_toggle_denied_without_manage_permission(client, viewer):
    equipment = make_equipment()
    client.force_login(viewer)

    response = client.post(reverse("equipment_toggle_active", args=[equipment.pk]))

    assert response.status_code == 403
    equipment.refresh_from_db()
    assert equipment.is_active is True
