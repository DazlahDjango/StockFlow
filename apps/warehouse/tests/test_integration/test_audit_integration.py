import pytest


pytestmark = pytest.mark.django_db


def test_warehouse_create_emits_audit(actor, tenant):
    from apps.warehouse.services.warehouse import WarehouseLifecycleService
    from apps.common.models import AuditEvent
    before = AuditEvent.objects.filter(target_type="warehouse.warehouse").count()
    WarehouseLifecycleService.create(actor, tenant=tenant, name="Audit Warehouse", code="WH-AUDIT-1")
    after = AuditEvent.objects.filter(target_type="warehouse.warehouse").count()
    assert after == before + 1


def test_warehouse_activate_emits_audit(actor, warehouse):
    from apps.warehouse.services.warehouse import WarehouseLifecycleService
    from apps.warehouse.constants import WarehouseStatus
    from apps.common.models import AuditEvent
    warehouse.status = WarehouseStatus.DRAFT
    warehouse.save(update_fields=["status"])
    before = AuditEvent.objects.filter(target_type="warehouse.warehouse", metadata__warehouse_event="warehouse.warehouse_activated").count()
    WarehouseLifecycleService.activate(actor, warehouse=warehouse)
    after = AuditEvent.objects.filter(target_type="warehouse.warehouse", metadata__warehouse_event="warehouse.warehouse_activated").count()
    assert after == before + 1


def test_location_create_emits_audit(actor, warehouse):
    from apps.warehouse.services.location import LocationLifecycleService
    from apps.common.models import AuditEvent
    before = AuditEvent.objects.filter(target_type="warehouse.location").count()
    LocationLifecycleService.create(actor, warehouse=warehouse, name="Audit Loc", code="AUDIT-LOC")
    after = AuditEvent.objects.filter(target_type="warehouse.location").count()
    assert after == before + 1


def test_assignment_create_emits_audit(actor, warehouse, third_user):
    from apps.warehouse.services.assignment import AssignmentLifecycleService
    from apps.common.models import AuditEvent
    before = AuditEvent.objects.filter(target_type="warehouse.user_assignment").count()
    AssignmentLifecycleService.assign(actor, warehouse=warehouse, user=third_user)
    after = AuditEvent.objects.filter(target_type="warehouse.user_assignment").count()
    assert after == before + 1


def test_capacity_create_emits_audit(actor, warehouse):
    from apps.warehouse.services.capacity import CapacityLifecycleService
    from apps.common.models import AuditEvent
    before = AuditEvent.objects.filter(target_type="warehouse.capacity").count()
    CapacityLifecycleService.create(actor, warehouse=warehouse, capacity=500)
    after = AuditEvent.objects.filter(target_type="warehouse.capacity").count()
    assert after == before + 1


def test_settings_update_emits_audit(actor, warehouse, settings_obj):
    from apps.warehouse.services.settings import SettingsUpdateService
    from apps.common.models import AuditEvent
    before = AuditEvent.objects.filter(target_type="warehouse.warehouse_settings").count()
    SettingsUpdateService.update(actor, settings=settings_obj, data={"allow_negative_stock": True})
    after = AuditEvent.objects.filter(target_type="warehouse.warehouse_settings").count()
    assert after == before + 1