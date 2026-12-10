# apps/catalog/tests/test_services/test_product_attribute.py

import pytest

from apps.catalog.exceptions import (
    AttributeRequiredError,
    AttributeScopeMismatchError,
    AttributeValueTypeMismatchError,
    ProductAttributeNotFoundError,
    SkuAlreadyExistsError,
)
from apps.catalog.models import ProductAttribute, ProductAttributeValue
from apps.catalog.services import ProductAttributeService, ProductAttributeValueService, SoftDeleteService


def test_create_attribute(actor, tenant):
    attr = ProductAttributeService.create_attribute(
        actor=actor,
        tenant=tenant,
        payload={"name": "Size", "code": "size", "value_type": "text"},
    )
    assert attr.pk is not None
    assert attr.code == "size"


def test_create_attribute_duplicate_code_raises(actor, tenant, attribute):
    with pytest.raises(SkuAlreadyExistsError):
        ProductAttributeService.create_attribute(actor=actor, tenant=tenant, payload={"name": "Dup", "code": attribute.code, "value_type": "text"})


def test_update_attribute(actor, tenant, attribute):
    updated = ProductAttributeService.update_attribute(actor=actor, tenant=tenant, attribute=attribute, payload={"name": "Colour"})
    assert updated.name == "Colour"


def test_get_attribute_not_found(actor, tenant):
    with pytest.raises(ProductAttributeNotFoundError):
        ProductAttributeService.get_attribute(actor=actor, tenant=tenant, attribute_id="00000000-0000-0000-0000-000000000000")


def test_set_attribute_value_on_product(actor, tenant, attribute, product):
    value = ProductAttributeValueService.set_attribute_value(actor=actor, tenant=tenant, attribute=attribute, product=product, payload={"value_text": "red"})
    assert value.pk is not None
    assert value.value_text == "red"


def test_set_attribute_value_required_missing_raises(actor, tenant):
    attribute = ProductAttributeService.create_attribute(
        actor=actor,
        tenant=tenant,
        payload={"name": "Required", "code": "req", "value_type": "text", "is_required": True},
    )
    from apps.catalog.models import Product
    product = Product.objects.create(tenant=tenant, name="P", slug="p", sku="SKU-REQ-1")
    with pytest.raises(AttributeRequiredError):
        ProductAttributeValueService.set_attribute_value(actor=actor, tenant=tenant, attribute=attribute, product=product, payload={})


def test_set_attribute_value_scope_mismatch_raises(actor, tenant, product, variant):
    from apps.catalog.constants import AttributeScope
    attribute = ProductAttributeService.create_attribute(
        actor=actor,
        tenant=tenant,
        payload={"name": "Variant Only", "code": "vonly", "value_type": "text", "scope": AttributeScope.VARIANT},
    )
    with pytest.raises(AttributeScopeMismatchError):
        ProductAttributeValueService.set_attribute_value(actor=actor, tenant=tenant, attribute=attribute, product=product, payload={"value_text": "x"})


def test_set_attribute_value_type_mismatch_raises(actor, tenant):
    attribute = ProductAttributeService.create_attribute(
        actor=actor,
        tenant=tenant,
        payload={"name": "Numeric", "code": "num", "value_type": "number"},
    )
    from apps.catalog.models import Product
    product = Product.objects.create(tenant=tenant, name="P2", slug="p2", sku="SKU-NUM-1")
    with pytest.raises(AttributeValueTypeMismatchError):
        ProductAttributeValueService.set_attribute_value(actor=actor, tenant=tenant, attribute=attribute, product=product, payload={"value_text": "not a number"})


def test_set_attribute_value_updates_existing(actor, tenant, attribute, product):
    first = ProductAttributeValueService.set_attribute_value(actor=actor, tenant=tenant, attribute=attribute, product=product, payload={"value_text": "red"})
    second = ProductAttributeValueService.set_attribute_value(actor=actor, tenant=tenant, attribute=attribute, product=product, payload={"value_text": "blue"})
    assert first.pk == second.pk
    assert second.value_text == "blue"


def test_remove_attribute_value(actor, tenant, attribute_value):
    ProductAttributeValueService.remove_attribute_value(actor=actor, tenant=tenant, value=attribute_value)
    assert ProductAttributeValue.objects.for_tenant(attribute_value.tenant).filter(pk=attribute_value.pk).exists() is False