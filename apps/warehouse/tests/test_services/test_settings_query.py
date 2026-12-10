import pytest


pytestmark = pytest.mark.django_db


def test_get_settings(actor, warehouse, settings_obj):
    from apps.warehouse.services.settings import SettingsQueryService
    s = SettingsQueryService.get(actor, warehouse=warehouse)
    assert s.pk == settings_obj.pk


def test_effective_returns_flat_dict(actor, warehouse, settings_obj):
    from apps.warehouse.services.settings import SettingsQueryService
    data = SettingsQueryService.effective(actor, warehouse=warehouse)
    assert "allow_negative_stock" in data
    assert "warehouse_id" in data


def test_custom_map_returns_dict(actor, warehouse, settings_obj):
    from apps.warehouse.services.settings import SettingsQueryService
    data = SettingsQueryService.custom_map(actor, warehouse=warehouse, field="custom_labels")
    assert isinstance(data, dict)