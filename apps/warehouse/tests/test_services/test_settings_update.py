import pytest


pytestmark = pytest.mark.django_db


def test_update_boolean(actor, settings_obj):
    from apps.warehouse.services.settings import SettingsUpdateService
    s = SettingsUpdateService.update(actor, settings=settings_obj, data={"allow_negative_stock": True})
    assert s.allow_negative_stock is True


def test_update_enum_valid(actor, settings_obj):
    from apps.warehouse.services.settings import SettingsUpdateService
    from apps.warehouse.constants import LocationCodeStrategy
    s = SettingsUpdateService.update(actor, settings=settings_obj, data={"location_code_strategy": LocationCodeStrategy.MANUAL})
    assert s.location_code_strategy == "manual"


def test_update_enum_invalid_raises(actor, settings_obj):
    from apps.warehouse.services.settings import SettingsUpdateService
    from apps.common.exceptions import DomainError
    with pytest.raises(DomainError):
        SettingsUpdateService.update(actor, settings=settings_obj, data={"location_code_strategy": "bogus"})


def test_update_unknown_field_raises(actor, settings_obj):
    from apps.warehouse.services.settings import SettingsUpdateService
    from apps.common.exceptions import DomainError
    with pytest.raises(DomainError):
        SettingsUpdateService.update(actor, settings=settings_obj, data={"warehouse_id": "x"})


def test_set_default_location(actor, settings_obj, location):
    from apps.warehouse.services.settings import SettingsUpdateService
    s = SettingsUpdateService.set_default_location(actor, settings=settings_obj, role="receiving", location=location)
    assert s.default_receiving_location_id == location.pk