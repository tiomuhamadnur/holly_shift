"""Tests for the personnel master list and activation toggle (P2-T01)."""
import pytest
from django.urls import reverse

from apps.accounts.models import Permission, Role, User
from apps.audit.models import AuditLog
from apps.master.models import Personnel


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
        username="viewer",
        password="S3cretPass!",
        role=make_role("viewer", "master.view"),
    )


@pytest.fixture
def manager(db):
    return User.objects.create_user(
        username="manager",
        password="S3cretPass!",
        role=make_role("manager", "master.view", "master.manage"),
    )


def make_personnel(**kwargs):
    defaults = {
        "code": "P-001",
        "name": "Ayu Lestari",
        "type": Personnel.Type.ORGANIK,
    }
    defaults.update(kwargs)
    return Personnel.objects.create(**defaults)


@pytest.mark.django_db
def test_list_requires_login(client):
    response = client.get(reverse("personnel_list"))

    assert response.status_code == 302
    assert reverse("login") in response["Location"]


@pytest.mark.django_db
def test_list_denies_without_permission(client):
    user = User.objects.create_user(username="plain", password="S3cretPass!")
    client.force_login(user)

    response = client.get(reverse("personnel_list"))

    assert response.status_code == 403


@pytest.mark.django_db
def test_list_shows_personnel(client, viewer):
    make_personnel(code="P-100", name="Budi Santoso")
    client.force_login(viewer)

    response = client.get(reverse("personnel_list"))

    assert response.status_code == 200
    assert b"P-100" in response.content
    assert b"Budi Santoso" in response.content


@pytest.mark.django_db
def test_search_matches_code_or_name(client, viewer):
    make_personnel(code="P-100", name="Budi Santoso")
    make_personnel(code="P-200", name="Citra Dewi")
    client.force_login(viewer)

    response = client.get(reverse("personnel_list"), {"q": "citra"})

    codes = [person.code for person in response.context["personnel_list"]]
    assert codes == ["P-200"]


@pytest.mark.django_db
def test_filter_by_type(client, viewer):
    make_personnel(code="P-100", type=Personnel.Type.ORGANIK)
    make_personnel(code="P-200", type=Personnel.Type.TAD)
    client.force_login(viewer)

    response = client.get(reverse("personnel_list"), {"type": Personnel.Type.TAD})

    codes = [person.code for person in response.context["personnel_list"]]
    assert codes == ["P-200"]


@pytest.mark.django_db
def test_filter_by_inactive_status(client, viewer):
    make_personnel(code="P-100", is_active=True)
    make_personnel(code="P-200", is_active=False)
    client.force_login(viewer)

    response = client.get(reverse("personnel_list"), {"active": "0"})

    codes = [person.code for person in response.context["personnel_list"]]
    assert codes == ["P-200"]


@pytest.mark.django_db
def test_pagination_splits_personnel(client, viewer):
    for index in range(26):
        make_personnel(code=f"P-{index:03d}", name=f"Person {index:03d}")
    client.force_login(viewer)

    first = client.get(reverse("personnel_list"))
    second = client.get(reverse("personnel_list"), {"page": 2})

    assert first.context["is_paginated"] is True
    assert first.context["page_obj"].paginator.num_pages == 2
    assert len(first.context["personnel_list"]) == 25
    assert len(second.context["personnel_list"]) == 1


@pytest.mark.django_db
def test_toggle_deactivates_and_audits(client, manager):
    person = make_personnel()
    client.force_login(manager)

    response = client.post(reverse("personnel_toggle_active", args=[person.pk]))

    assert response.status_code == 302
    person.refresh_from_db()
    assert person.is_active is False
    log = AuditLog.objects.get(entity="Personnel", entity_id=str(person.pk))
    assert log.action == AuditLog.Action.UPDATE
    assert log.before == {"is_active": True}
    assert log.after == {"is_active": False}


@pytest.mark.django_db
def test_toggle_reactivates(client, manager):
    person = make_personnel(is_active=False)
    client.force_login(manager)

    client.post(reverse("personnel_toggle_active", args=[person.pk]))

    person.refresh_from_db()
    assert person.is_active is True


@pytest.mark.django_db
def test_toggle_denied_without_manage_permission(client, viewer):
    person = make_personnel()
    client.force_login(viewer)

    response = client.post(reverse("personnel_toggle_active", args=[person.pk]))

    assert response.status_code == 403
    person.refresh_from_db()
    assert person.is_active is True


@pytest.mark.django_db
def test_toggle_rejects_get(client, manager):
    person = make_personnel()
    client.force_login(manager)

    response = client.get(reverse("personnel_toggle_active", args=[person.pk]))

    assert response.status_code == 405

@pytest.mark.django_db
def test_create_requires_manage_permission(client, viewer):
    client.force_login(viewer)

    response = client.get(reverse("personnel_create"))

    assert response.status_code == 403


@pytest.mark.django_db
def test_create_personnel(client, manager):
    client.force_login(manager)

    response = client.post(
        reverse("personnel_create"),
        {
            "code": "P-300",
            "name": "Dian Pratama",
            "type": Personnel.Type.TAD,
            "position": "Teknisi",
            "phone": "08123456789",
            "is_active": "on",
        },
    )

    assert response.status_code == 302
    person = Personnel.objects.get(code="P-300")
    assert person.name == "Dian Pratama"
    assert person.type == Personnel.Type.TAD
    log = AuditLog.objects.get(
        entity="Personnel", entity_id=str(person.pk), action=AuditLog.Action.CREATE
    )
    assert log.after["code"] == "P-300"


@pytest.mark.django_db
def test_create_rejects_duplicate_code(client, manager):
    make_personnel(code="P-300")
    client.force_login(manager)

    response = client.post(
        reverse("personnel_create"),
        {
            "code": "P-300",
            "name": "Duplicate",
            "type": Personnel.Type.ORGANIK,
            "is_active": "on",
        },
    )

    assert response.status_code == 200
    assert Personnel.objects.filter(code="P-300").count() == 1
    assert response.context["form"].errors["code"]


@pytest.mark.django_db
def test_update_personnel(client, manager):
    person = make_personnel(code="P-400", name="Old Name")
    client.force_login(manager)

    response = client.post(
        reverse("personnel_update", args=[person.pk]),
        {
            "code": "P-400",
            "name": "New Name",
            "type": Personnel.Type.ORGANIK,
            "position": "Supervisor",
            "phone": "",
            "is_active": "on",
        },
    )

    assert response.status_code == 302
    person.refresh_from_db()
    assert person.name == "New Name"
    log = AuditLog.objects.get(
        entity="Personnel", entity_id=str(person.pk), action=AuditLog.Action.UPDATE
    )
    assert log.before["name"] == "Old Name"
    assert log.after["name"] == "New Name"


@pytest.mark.django_db
def test_update_requires_manage_permission(client, viewer):
    person = make_personnel()
    client.force_login(viewer)

    response = client.get(reverse("personnel_update", args=[person.pk]))

    assert response.status_code == 403
