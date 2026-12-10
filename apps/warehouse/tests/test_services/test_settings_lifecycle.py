import pytest


pytestmark = pytest.mark.django_db


def test_ensure_for_warehouse_idempotent(actor, warehouse):
    from apps.warehouse.services.settings import SettingsLifecycleService
    from apps.warehouse.models import WarehouseSettings
    WarehouseSettings.objects.filter(warehouse=warehouse).delete()
    s1 = SettingsLifecycleService.ensure_for_warehouse(actor, warehouse=warehouse)
    s2 = SettingsLifecycleService.ensure_for_warehouse(actor, warehouse=warehouse)
    assert s1.pk == s2.pk


def test_reset_to_defaults(actor, warehouse):
    from apps.warehouse.services.settings import SettingsLifecycleService, SettingsUpdateService
    from apps.warehouse.models import WarehouseSettings
    settings_obj = WarehouseSettings.objects.for_warehouse(warehouse).first()
    SettingsUpdateService.update(actor, settings=settings_obj, data={"allow_negative_stock": True})
    s = SettingsLifecycleService.reset_to_defaults(actor, settings=settings_obj)
    assert s.allow_negative_stock is False