import pytest


pytestmark = pytest.mark.django_db


def test_create_capacity(actor, warehouse):
    from apps.warehouse.services.capacity import CapacityLifecycleService
    c = CapacityLifecycleService.create(actor, warehouse=warehouse, capacity=500)
    assert c.capacity == 500
    assert c.used == 0


def test_create_custom_unit_without_label_raises(actor, warehouse):
    from apps.warehouse.services.capacity import CapacityLifecycleService
    from apps.common.exceptions import DomainError
    with pytest.raises(DomainError):
        CapacityLifecycleService.create(actor, warehouse=warehouse, capacity=500, unit="custom")


def test_create_duplicate_capacity_raises(actor, warehouse, capacity):
    from apps.warehouse.services.capacity import CapacityLifecycleService
    from apps.warehouse.exceptions import CapacityConflictError
    with pytest.raises(CapacityConflictError):
        CapacityLifecycleService.create(actor, warehouse=warehouse, capacity=200, unit=capacity.unit)


def test_update_limit(actor, capacity):
    from apps.warehouse.services.capacity import CapacityLifecycleService
    c = CapacityLifecycleService.update_limit(actor, capacity=capacity, new_capacity=2000)
    assert c.capacity == 2000


def test_update_limit_below_used_raises(actor, capacity):
    from apps.warehouse.services.capacity import CapacityLifecycleService
    from apps.common.exceptions import DomainError
    capacity.used = 500
    capacity.save(update_fields=["used"])
    with pytest.raises(DomainError):
        CapacityLifecycleService.update_limit(actor, capacity=capacity, new_capacity=100)


def test_set_enabled(actor, capacity):
    from apps.warehouse.services.capacity import CapacityLifecycleService
    c = CapacityLifecycleService.set_enabled(actor, capacity=capacity, enabled=False)
    assert c.is_enabled is False


def test_soft_delete_with_usage_raises(actor, capacity):
    from apps.warehouse.services.capacity import CapacityLifecycleService
    from apps.common.exceptions import DomainError
    capacity.used = 10
    capacity.save(update_fields=["used"])
    with pytest.raises(DomainError):
        CapacityLifecycleService.soft_delete(actor, capacity=capacity)