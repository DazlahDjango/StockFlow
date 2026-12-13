import pytest

from scripts.seed import seed_all


pytestmark = pytest.mark.django_db


def test_seed_data_builds_three_tenants_and_is_idempotent():
    result = seed_all(password="SeedTest-Password9!")

    assert len(result["tenants"]) == 3
    for tenant in result["tenants"]:
        assert tenant.pk is not None
        assert tenant.owner_id == result["owners"][tenant.slug].pk
        assert len(result["members"][tenant.slug]) == 10
        assert len(result["warehouses"][tenant.slug]) == 2
        assert all(user.is_email_verified and user.status == "active" for user in result["members"][tenant.slug])

    second_result = seed_all(password="SeedTest-Password9!")

    assert [tenant.pk for tenant in result["tenants"]] == [
        tenant.pk for tenant in second_result["tenants"]
    ]

    from apps.common.constants import UserRole
    from apps.tenants.models import TenantMembership
    from apps.warehouse.models import (
        Location,
        UserWarehouseAssignment,
        Warehouse,
        WarehouseCapacity,
        WarehouseSettings,
    )

    for tenant in second_result["tenants"]:
        assert TenantMembership.objects.for_tenant(tenant).active().count() == 11
        assert set(
            TenantMembership.objects.for_tenant(tenant).active().values_list("role", flat=True)
        ) == set(UserRole.values)
        assert Warehouse.objects.for_tenant(tenant).count() == 2
        assert Warehouse.objects.for_tenant(tenant).filter(is_default=True).count() == 1
        assert Location.objects.for_tenant(tenant).count() == 12
        assert WarehouseCapacity.objects.for_tenant(tenant).count() == 4
        assert UserWarehouseAssignment.objects.for_tenant(tenant).filter(
            status="active"
        ).count() == 6
        for warehouse in Warehouse.objects.for_tenant(tenant):
            settings = WarehouseSettings.objects.for_warehouse(warehouse).first()
            assert settings is not None
            assert settings.default_receiving_location_id is not None
            assert settings.default_dispatch_location_id is not None
            assert settings.default_returns_location_id is not None
            assert settings.default_quarantine_location_id is not None
