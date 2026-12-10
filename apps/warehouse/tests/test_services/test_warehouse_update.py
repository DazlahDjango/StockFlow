import pytest


pytestmark = pytest.mark.django_db


def test_update_details(actor, warehouse):
    from apps.warehouse.services.warehouse import WarehouseUpdateService
    w = WarehouseUpdateService.update_details(actor, warehouse=warehouse, data={"name": "Renamed"})
    assert w.name == "Renamed"


def test_update_details_unknown_field_raises(actor, warehouse):
    from apps.warehouse.services.warehouse import WarehouseUpdateService
    from apps.common.exceptions import DomainError
    with pytest.raises(DomainError):
        WarehouseUpdateService.update_details(actor, warehouse=warehouse, data={"is_deleted": True})


def test_update_code_conflict_raises(actor, warehouse, tenant):
    from apps.warehouse.services.warehouse import WarehouseLifecycleService, WarehouseUpdateService
    from apps.warehouse.exceptions import WarehouseCodeConflictError
    other = WarehouseLifecycleService.create(actor, tenant=tenant, name="Other", code="WH-OTHER")
    with pytest.raises(WarehouseCodeConflictError):
        WarehouseUpdateService.update_details(actor, warehouse=other, data={"code": warehouse.code})


def test_update_archived_raises(actor, warehouse):
    from apps.warehouse.services.warehouse import WarehouseLifecycleService, WarehouseUpdateService
    from apps.warehouse.exceptions import WarehouseArchivedError
    WarehouseLifecycleService.archive(actor, warehouse=warehouse)
    with pytest.raises(WarehouseArchivedError):
        WarehouseUpdateService.update_details(actor, warehouse=warehouse, data={"name": "X"})