# apps/catalog/tests/test_services/test_unit_of_measure.py

import pytest

from apps.catalog.constants import CatalogStatus
from apps.catalog.exceptions import (
    CatalogPermissionDenied,
    SkuAlreadyExistsError,
    UnitOfMeasureInUseError,
    UnitOfMeasureNotFoundError,
)
from apps.catalog.models import UnitOfMeasure
from apps.catalog.services import ActivationService, SoftDeleteService, UnitOfMeasureService


def test_create_uom(actor, tenant):
    uom = UnitOfMeasureService.create_unit_of_measure(
        actor=actor,
        tenant=tenant,
        payload={"name": "Kilogram", "code": "KG", "symbol": "kg", "uom_type": "weight"},
    )
    assert uom.pk is not None
    assert uom.code == "KG"


def test_create_uom_duplicate_code_raises(actor, tenant, unit_of_measure):
    with pytest.raises(SkuAlreadyExistsError):
        UnitOfMeasureService.create_unit_of_measure(actor=actor, tenant=tenant, payload={"name": "Dup", "code": unit_of_measure.code})


def test_update_uom(actor, tenant, unit_of_measure):
    updated = UnitOfMeasureService.update_unit_of_measure(actor=actor, tenant=tenant, unit_of_measure=unit_of_measure, payload={"name": "Pieces"})
    assert updated.name == "Pieces"


def test_activate_uom(actor, tenant):
    uom = UnitOfMeasureService.create_unit_of_measure(actor=actor, tenant=tenant, payload={"name": "Box", "code": "BOX"})
    activated = ActivationService.activate_unit_of_measure(actor=actor, tenant=tenant, unit_of_measure=uom)
    assert activated.status == CatalogStatus.ACTIVE


def test_delete_uom_in_use_raises(actor, tenant, unit_of_measure, product):
    with pytest.raises(UnitOfMeasureInUseError):
        SoftDeleteService.soft_delete_unit_of_measure(actor=actor, tenant=tenant, unit_of_measure=unit_of_measure)


def test_soft_delete_uom(actor, tenant):
    uom = UnitOfMeasureService.create_unit_of_measure(actor=actor, tenant=tenant, payload={"name": "Gallon", "code": "GAL"})
    SoftDeleteService.soft_delete_unit_of_measure(actor=actor, tenant=tenant, unit_of_measure=uom)
    assert UnitOfMeasure.objects.for_tenant(tenant).filter(pk=uom.pk).exists() is False


def test_restore_uom(actor, tenant):
    uom = UnitOfMeasureService.create_unit_of_measure(actor=actor, tenant=tenant, payload={"name": "Meter", "code": "MTR"})
    SoftDeleteService.soft_delete_unit_of_measure(actor=actor, tenant=tenant, unit_of_measure=uom)
    restored = UnitOfMeasureService.restore_unit_of_measure(actor=actor, tenant=tenant, unit_of_measure=UnitOfMeasure.objects.all_objects().get(pk=uom.pk))
    assert restored.is_deleted is False


def test_get_uom_not_found(actor, tenant):
    with pytest.raises(UnitOfMeasureNotFoundError):
        UnitOfMeasureService.get_unit_of_measure(actor=actor, tenant=tenant, unit_of_measure_id="00000000-0000-0000-0000-000000000000")