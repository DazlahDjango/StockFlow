import pytest


pytestmark = pytest.mark.django_db


def test_create_warehouse(actor, tenant):
    from apps.warehouse.services.warehouse import WarehouseLifecycleService
    from apps.warehouse.models import WarehouseSettings
    w = WarehouseLifecycleService.create(actor, tenant=tenant, name="New WH", code="WH-NEW-1")
    assert w.pk is not None
    assert w.status == "draft"
    assert WarehouseSettings.objects.filter(warehouse=w).exists()


def test_create_warehouse_auto_code(actor, tenant):
    from apps.warehouse.services.warehouse import WarehouseLifecycleService
    w = WarehouseLifecycleService.create(actor, tenant=tenant, name="Auto Code WH")
    assert w.code.startswith("WH-")


def test_create_warehouse_duplicate_code_raises(actor, tenant, warehouse):
    from apps.warehouse.services.warehouse import WarehouseLifecycleService
    from apps.warehouse.exceptions import WarehouseCodeConflictError
    with pytest.raises(WarehouseCodeConflictError):
        WarehouseLifecycleService.create(actor, tenant=tenant, name="Dup", code=warehouse.code)


def test_activate(actor, warehouse):
    from apps.warehouse.services.warehouse import WarehouseLifecycleService
    from apps.warehouse.constants import WarehouseStatus
    warehouse.status = WarehouseStatus.DRAFT
    warehouse.save(update_fields=["status"])
    w = WarehouseLifecycleService.activate(actor, warehouse=warehouse)
    assert w.status == "active"
    assert w.activated_at is not None


def test_activate_already_active_raises(actor, warehouse):
    from apps.warehouse.services.warehouse import WarehouseLifecycleService
    from apps.warehouse.exceptions import WarehouseStateTransitionError
    with pytest.raises(WarehouseStateTransitionError):
        WarehouseLifecycleService.activate(actor, warehouse=warehouse)


def test_suspend(actor, warehouse):
    from apps.warehouse.services.warehouse import WarehouseLifecycleService
    w = WarehouseLifecycleService.suspend(actor, warehouse=warehouse)
    assert w.status == "suspended"
    assert w.suspended_at is not None


def test_resume_from_suspended(actor, warehouse):
    from apps.warehouse.services.warehouse import WarehouseLifecycleService
    WarehouseLifecycleService.suspend(actor, warehouse=warehouse)
    w = WarehouseLifecycleService.resume(actor, warehouse=warehouse)
    assert w.status == "active"
    assert w.suspended_at is None


def test_archive(actor, warehouse):
    from apps.warehouse.services.warehouse import WarehouseLifecycleService
    w = WarehouseLifecycleService.archive(actor, warehouse=warehouse)
    assert w.status == "archived"
    assert w.archived_at is not None


def test_archive_clears_default(actor, warehouse):
    from apps.warehouse.services.warehouse import WarehouseLifecycleService
    WarehouseLifecycleService.set_default(actor, warehouse=warehouse)
    w = WarehouseLifecycleService.archive(actor, warehouse=warehouse)
    assert w.is_default is False


def test_restore(actor, warehouse):
    from apps.warehouse.services.warehouse import WarehouseLifecycleService
    WarehouseLifecycleService.soft_delete(actor, warehouse=warehouse)
    w = WarehouseLifecycleService.restore(actor, warehouse=warehouse)
    assert w.is_deleted is False
    assert w.status == "draft"


def test_soft_delete_with_locations_raises(actor, warehouse, location):
    from apps.warehouse.services.warehouse import WarehouseLifecycleService
    from apps.common.exceptions import DomainError
    with pytest.raises(DomainError):
        WarehouseLifecycleService.soft_delete(actor, warehouse=warehouse)


def test_set_default(actor, warehouse):
    from apps.warehouse.services.warehouse import WarehouseLifecycleService
    w = WarehouseLifecycleService.set_default(actor, warehouse=warehouse)
    assert w.is_default is True


def test_set_default_demotes_previous(actor, tenant):
    from apps.warehouse.services.warehouse import WarehouseLifecycleService
    w1 = WarehouseLifecycleService.create(actor, tenant=tenant, name="WH1", code="WH-D1")
    w1 = WarehouseLifecycleService.activate(actor, warehouse=w1)
    WarehouseLifecycleService.set_default(actor, warehouse=w1)
    w2 = WarehouseLifecycleService.create(actor, tenant=tenant, name="WH2", code="WH-D2")
    w2 = WarehouseLifecycleService.activate(actor, warehouse=w2)
    WarehouseLifecycleService.set_default(actor, warehouse=w2)
    w1.refresh_from_db()
    w2.refresh_from_db()
    assert w1.is_default is False
    assert w2.is_default is True


def test_set_default_already_default_raises(actor, warehouse):
    from apps.warehouse.services.warehouse import WarehouseLifecycleService
    from apps.warehouse.exceptions import WarehouseAlreadyDefaultError
    WarehouseLifecycleService.set_default(actor, warehouse=warehouse)
    with pytest.raises(WarehouseAlreadyDefaultError):
        WarehouseLifecycleService.set_default(actor, warehouse=warehouse)