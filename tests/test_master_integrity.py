"""Tests for master-data integrity rules (P2-T09, BR-12)."""
from decimal import Decimal

import pytest
from django.db.models import ProtectedError

from apps.master.forms import (
    EquipmentForm,
    FunctionalLocationForm,
    JobTemplateForm,
    JobTemplateMaterialForm,
    JobTemplateToolForm,
)
from apps.master.models import (
    Equipment,
    FunctionalLocation,
    JobTemplate,
    JobTemplateMaterial,
    JobTemplateTool,
    Material,
    Tool,
)


@pytest.mark.django_db
def test_referenced_floc_cannot_be_deleted():
    parent = FunctionalLocation.objects.create(code="FL-P", name="Plant")
    FunctionalLocation.objects.create(code="FL-C", name="Room", parent=parent)

    with pytest.raises(ProtectedError):
        parent.delete()


@pytest.mark.django_db
def test_referenced_equipment_and_floc_protected_by_job_template():
    floc = FunctionalLocation.objects.create(code="FL-01", name="Hall")
    eq = Equipment.objects.create(code="EQ-01", name="AHU", default_location=floc)
    JobTemplate.objects.create(
        code="TPL-01",
        name="AHU Check",
        default_equipment=eq,
        default_location=floc,
    )

    with pytest.raises(ProtectedError):
        eq.delete()
    with pytest.raises(ProtectedError):
        floc.delete()


@pytest.mark.django_db
def test_referenced_material_and_tool_cannot_be_deleted():
    template = JobTemplate.objects.create(code="TPL-02", name="PM")
    mat = Material.objects.create(code="MAT-01", name="Oil", unit="liter")
    tool = Tool.objects.create(code="TL-01", name="Wrench", unit="unit")
    JobTemplateMaterial.objects.create(template=template, material=mat, qty=Decimal("1"))
    JobTemplateTool.objects.create(template=template, tool=tool, qty=Decimal("1"))

    with pytest.raises(ProtectedError):
        mat.delete()
    with pytest.raises(ProtectedError):
        tool.delete()


@pytest.mark.django_db
def test_inactive_choices_hidden_for_new_records_but_kept_for_existing():
    active_floc = FunctionalLocation.objects.create(code="FL-ACT", name="Active")
    inactive_floc = FunctionalLocation.objects.create(
        code="FL-OLD", name="Inactive", is_active=False
    )
    active_eq = Equipment.objects.create(code="EQ-ACT", name="Active EQ")
    inactive_eq = Equipment.objects.create(
        code="EQ-OLD", name="Inactive EQ", is_active=False
    )
    active_mat = Material.objects.create(code="M-ACT", name="Active Mat", unit="pcs")
    inactive_mat = Material.objects.create(
        code="M-OLD", name="Inactive Mat", unit="pcs", is_active=False
    )
    active_tool = Tool.objects.create(code="T-ACT", name="Active Tool", unit="pcs")
    inactive_tool = Tool.objects.create(
        code="T-OLD", name="Inactive Tool", unit="pcs", is_active=False
    )

    # New forms only offer active rows.
    assert list(FunctionalLocationForm().fields["parent"].queryset) == [active_floc]
    assert list(EquipmentForm().fields["default_location"].queryset) == [active_floc]
    new_tpl = JobTemplateForm()
    assert list(new_tpl.fields["default_equipment"].queryset) == [active_eq]
    assert list(new_tpl.fields["default_location"].queryset) == [active_floc]
    assert list(JobTemplateMaterialForm().fields["material"].queryset) == [active_mat]
    assert list(JobTemplateToolForm().fields["tool"].queryset) == [active_tool]

    # Existing records keep their already-referenced inactive rows visible.
    tpl = JobTemplate.objects.create(
        code="TPL-HIST",
        name="Legacy",
        default_equipment=inactive_eq,
        default_location=inactive_floc,
    )
    mat_item = JobTemplateMaterial.objects.create(
        template=tpl, material=inactive_mat, qty=Decimal("1")
    )
    tool_item = JobTemplateTool.objects.create(
        template=tpl, tool=inactive_tool, qty=Decimal("1")
    )

    edit_tpl = JobTemplateForm(instance=tpl)
    assert set(edit_tpl.fields["default_equipment"].queryset) == {active_eq, inactive_eq}
    assert set(edit_tpl.fields["default_location"].queryset) == {active_floc, inactive_floc}
    assert set(JobTemplateMaterialForm(instance=mat_item).fields["material"].queryset) == {
        active_mat,
        inactive_mat,
    }
    assert set(JobTemplateToolForm(instance=tool_item).fields["tool"].queryset) == {
        active_tool,
        inactive_tool,
    }
