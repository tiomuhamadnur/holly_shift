"""Tests for the functional location master (P2-T04)."""
import pytest
from django.urls import reverse

from apps.accounts.models import Permission, Role, User
from apps.audit.models import AuditLog
from apps.master.models import FunctionalLocation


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
        username="floc-viewer",
        password="S3cretPass!",
        role=make_role("floc-viewer", "master.view"),
    )


@pytest.fixture
def manager(db):
    return User.objects.create_user(
        username="floc-manager",
        password="S3cretPass!",
        role=make_role("floc-manager", "master.view", "master.manage"),
    )


def make_floc(**kwargs):
    defaults = {"code": "FL-001", "name": "Main Building"}
    defaults.update(kwargs)
    return FunctionalLocation.objects.create(**defaults)


@pytest.mark.django_db
def test_list_requires_login(client):
    response = client.get(reverse("floc_list"))

    assert response.status_code == 302
    assert reverse("login") in response["Location"]


@pytest.mark.django_db
def test_list_denies_without_permission(client):
    user = User.objects.create_user(username="plain-floc", password="S3cretPass!")
    client.force_login(user)

    response = client.get(reverse("floc_list"))

    assert response.status_code == 403


@pytest.mark.django_db
def test_list_shows_parent(client, viewer):
    parent = make_floc(code="FL-P", name="Plant")
    make_floc(code="FL-C", name="Pump Room", parent=parent)
    client.force_login(viewer)

    response = client.get(reverse("floc_list"))

    assert response.status_code == 200
    assert b"FL-C" in response.content
    assert b"Pump Room" in response.content
    assert b"FL-P" in response.content


@pytest.mark.django_db
def test_search_matches_parent_name(client, viewer):
    parent = make_floc(code="FL-P", name="Utility Area")
    make_floc(code="FL-C", name="Pump", parent=parent)
    client.force_login(viewer)

    response = client.get(reverse("floc_list"), {"q": "utility"})

    codes = [floc.code for floc in response.context["floc_list"]]
    assert "FL-C" in codes


@pytest.mark.django_db
def test_create_requires_manage_permission(client, viewer):
    client.force_login(viewer)

    response = client.get(reverse("floc_create"))

    assert response.status_code == 403


@pytest.mark.django_db
def test_create_floc_with_parent_and_audit(client, manager):
    parent = make_floc(code="FL-P", name="Plant")
    client.force_login(manager)

    response = client.post(
        reverse("floc_create"),
        {
            "code": "FL-C",
            "name": "Pump Room",
            "parent": parent.pk,
            "is_active": "on",
        },
    )

    assert response.status_code == 302
    floc = FunctionalLocation.objects.get(code="FL-C")
    assert floc.parent == parent
    log = AuditLog.objects.get(
        entity="FunctionalLocation",
        entity_id=str(floc.pk),
        action=AuditLog.Action.CREATE,
    )
    assert log.after["code"] == "FL-C"
    assert log.after["parent_id"] == parent.pk


@pytest.mark.django_db
def test_create_rejects_duplicate_code(client, manager):
    make_floc(code="FL-C")
    client.force_login(manager)

    response = client.post(
        reverse("floc_create"),
        {"code": "FL-C", "name": "Duplicate", "is_active": "on"},
    )

    assert response.status_code == 200
    assert FunctionalLocation.objects.filter(code="FL-C").count() == 1
    assert response.context["form"].errors["code"]


@pytest.mark.django_db
def test_update_floc_and_audit(client, manager):
    floc = make_floc(name="Old Name")
    client.force_login(manager)

    response = client.post(
        reverse("floc_update", args=[floc.pk]),
        {"code": "FL-001", "name": "New Name", "parent": "", "is_active": "on"},
    )

    assert response.status_code == 302
    floc.refresh_from_db()
    assert floc.name == "New Name"
    log = AuditLog.objects.get(
        entity="FunctionalLocation",
        entity_id=str(floc.pk),
        action=AuditLog.Action.UPDATE,
    )
    assert log.before["name"] == "Old Name"
    assert log.after["name"] == "New Name"


@pytest.mark.django_db
def test_update_requires_manage_permission(client, viewer):
    floc = make_floc()
    client.force_login(viewer)

    response = client.get(reverse("floc_update", args=[floc.pk]))

    assert response.status_code == 403


@pytest.mark.django_db
def test_update_rejects_self_as_parent(client, manager):
    floc = make_floc()
    client.force_login(manager)

    response = client.post(
        reverse("floc_update", args=[floc.pk]),
        {"code": "FL-001", "name": "Main Building", "parent": floc.pk, "is_active": "on"},
    )

    assert response.status_code == 200
    assert response.context["form"].errors["parent"]
    floc.refresh_from_db()
    assert floc.parent is None


@pytest.mark.django_db
def test_update_rejects_parent_cycle(client, manager):
    root = make_floc(code="FL-A", name="Root")
    child = make_floc(code="FL-B", name="Child", parent=root)
    client.force_login(manager)

    response = client.post(
        reverse("floc_update", args=[root.pk]),
        {"code": "FL-A", "name": "Root", "parent": child.pk, "is_active": "on"},
    )

    assert response.status_code == 200
    assert response.context["form"].errors["parent"]
    root.refresh_from_db()
    assert root.parent is None


@pytest.mark.django_db
def test_toggle_deactivates_and_audits(client, manager):
    floc = make_floc()
    client.force_login(manager)

    response = client.post(reverse("floc_toggle_active", args=[floc.pk]))

    assert response.status_code == 302
    floc.refresh_from_db()
    assert floc.is_active is False
    log = AuditLog.objects.get(
        entity="FunctionalLocation",
        entity_id=str(floc.pk),
        action=AuditLog.Action.UPDATE,
    )
    assert log.before == {"is_active": True}
    assert log.after == {"is_active": False}


@pytest.mark.django_db
def test_toggle_denied_without_manage_permission(client, viewer):
    floc = make_floc()
    client.force_login(viewer)

    response = client.post(reverse("floc_toggle_active", args=[floc.pk]))

    assert response.status_code == 403
    floc.refresh_from_db()
    assert floc.is_active is True
