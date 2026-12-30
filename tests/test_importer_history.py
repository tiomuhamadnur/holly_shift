"""Tests for import batch history, audit and downloads (P2-T13, FR-IMP-07)."""
import pytest
from django.urls import reverse

from apps.accounts.models import Permission, Role, User
from apps.audit.models import AuditLog
from apps.importer.models import ImportBatch
from apps.importer.services import record_import_batch
from apps.importer.specs import ImportErrorItem, ImportResult


def make_role(code, *permission_codes):
    role = Role.objects.create(code=code, name=code.title())
    for permission_code in permission_codes:
        permission, _ = Permission.objects.get_or_create(
            code=permission_code, defaults={"name": permission_code}
        )
        role.permissions.add(permission)
    return role


@pytest.fixture
def importer_user(db):
    return User.objects.create_user(
        username="importer-user",
        password="S3cretPass!",
        role=make_role("importer-user", "master.import"),
    )


@pytest.fixture
def viewer_user(db):
    return User.objects.create_user(
        username="viewer-only",
        password="S3cretPass!",
        role=make_role("viewer-only", "master.view"),
    )


@pytest.mark.django_db
def test_record_import_batch_success_writes_audit(importer_user):
    result = ImportResult(
        ok=True,
        template_key="material",
        template_version="v1",
        counts={"material": 5},
        committed=True,
    )

    batch = record_import_batch(
        result=result,
        filename="materials.xlsx",
        actor=importer_user,
    )

    assert batch.status == ImportBatch.Status.SUCCESS
    assert batch.total_rows == 5
    assert batch.error_count == 0
    assert batch.uploaded_by == importer_user
    log = AuditLog.objects.get(
        entity="ImportBatch",
        entity_id=str(batch.pk),
        action=AuditLog.Action.IMPORT,
    )
    assert log.after["status"] == "SUCCESS"
    assert log.after["total_rows"] == 5


@pytest.mark.django_db
def test_record_import_batch_failure_persists_errors(importer_user):
    result = ImportResult(
        ok=False,
        template_key="equipment",
        template_version="v1",
        counts={"equipment": 2},
        errors=[
            ImportErrorItem(
                sheet="equipment",
                row=2,
                column="code",
                value="EQ-1",
                reason="Duplicate code",
            )
        ],
    )

    batch = record_import_batch(
        result=result,
        filename="equipment.xlsx",
        actor=importer_user,
    )

    assert batch.status == ImportBatch.Status.FAILED
    assert batch.error_count == 1
    assert len(batch.error_items()) == 1
    assert batch.error_items()[0].column == "code"


@pytest.mark.django_db
def test_history_views_require_master_import_permission(client, viewer_user, importer_user):
    batch = record_import_batch(
        result=ImportResult(
            ok=False,
            template_key="tool",
            template_version="v1",
            errors=[
                ImportErrorItem(
                    sheet="tool",
                    row=2,
                    column="name",
                    value="",
                    reason="Required",
                )
            ],
        ),
        filename="tools.xlsx",
        actor=importer_user,
    )

    client.force_login(viewer_user)
    assert client.get(reverse("import_batch_list")).status_code == 403
    assert client.get(reverse("import_batch_detail", args=[batch.pk])).status_code == 403
    assert client.get(reverse("import_batch_errors_download", args=[batch.pk])).status_code == 403

    client.force_login(importer_user)
    list_resp = client.get(reverse("import_batch_list"))
    assert list_resp.status_code == 200
    assert b"tools.xlsx" in list_resp.content

    detail_resp = client.get(reverse("import_batch_detail", args=[batch.pk]))
    assert detail_resp.status_code == 200
    assert b"Required" in detail_resp.content

    dl_resp = client.get(
        reverse("import_batch_errors_download", args=[batch.pk]), {"format": "csv"}
    )
    assert dl_resp.status_code == 200
    assert b"Required" in dl_resp.content
