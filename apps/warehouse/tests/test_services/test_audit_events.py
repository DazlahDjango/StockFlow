import pytest


pytestmark = pytest.mark.django_db


def test_audit_event_created_on_warehouse_activate(actor, warehouse):
    from apps.common.models import AuditEvent
    from apps.warehouse.services.warehouse import WarehouseLifecycleService
    from apps.warehouse.constants import WarehouseStatus
    warehouse.status = WarehouseStatus.DRAFT
    warehouse.save(update_fields=["status"])
    WarehouseLifecycleService.activate(actor, warehouse=warehouse)
    event = AuditEvent.objects.filter(target_type="warehouse.warehouse", target_id=str(warehouse.pk)).order_by("-created_at").first()
    assert event is not None
    assert event.action == "update"


def test_audit_event_contains_before_snapshot(actor, warehouse):
    from apps.common.models import AuditEvent
    from apps.warehouse.services.warehouse import WarehouseUpdateService
    WarehouseUpdateService.update_details(actor, warehouse=warehouse, data={"name": "Audited"})
    event = AuditEvent.objects.filter(target_type="warehouse.warehouse", target_id=str(warehouse.pk)).order_by("-created_at").first()
    assert event.before.get("name") == warehouse.name or "name" in event.before


def test_audit_event_tenant_matches(actor, warehouse):
    from apps.common.models import AuditEvent
    from apps.warehouse.services.warehouse import WarehouseLifecycleService
    WarehouseLifecycleService.set_default(actor, warehouse=warehouse)
    event = AuditEvent.objects.filter(target_type="warehouse.warehouse", target_id=str(warehouse.pk)).order_by("-created_at").first()
    assert event.tenant_id == warehouse.tenant_id