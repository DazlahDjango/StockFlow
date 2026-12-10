import pytest


pytestmark = pytest.mark.django_db


def test_check_within_limit(warehouse, capacity):
    from apps.warehouse.services.capacity import CapacityEnforcementService
    assert CapacityEnforcementService.check(warehouse=warehouse, requested=100) is True


def test_check_exceeded_raises(warehouse, capacity):
    from apps.warehouse.services.capacity import CapacityEnforcementService
    from apps.warehouse.exceptions import CapacityExceededError
    with pytest.raises(CapacityExceededError):
        CapacityEnforcementService.check(warehouse=warehouse, requested=2000)


def test_reserve_increments_used(warehouse, capacity):
    from apps.warehouse.services.capacity import CapacityEnforcementService
    CapacityEnforcementService.reserve(warehouse=warehouse, requested=200)
    capacity.refresh_from_db()
    assert capacity.used == 200


def test_reserve_exceeded_raises(warehouse, capacity):
    from apps.warehouse.services.capacity import CapacityEnforcementService
    from apps.warehouse.exceptions import CapacityExceededError
    with pytest.raises(CapacityExceededError):
        CapacityEnforcementService.reserve(warehouse=warehouse, requested=2000)


def test_release_decrements_used(warehouse, capacity):
    from apps.warehouse.services.capacity import CapacityEnforcementService
    capacity.used = 500
    capacity.save(update_fields=["used"])
    CapacityEnforcementService.release(warehouse=warehouse, requested=200)
    capacity.refresh_from_db()
    assert capacity.used == 300


def test_release_below_zero_clamps(warehouse, capacity):
    from apps.warehouse.services.capacity import CapacityEnforcementService
    capacity.used = 50
    capacity.save(update_fields=["used"])
    CapacityEnforcementService.release(warehouse=warehouse, requested=200)
    capacity.refresh_from_db()
    assert capacity.used == 0