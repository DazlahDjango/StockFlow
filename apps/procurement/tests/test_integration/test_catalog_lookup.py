import pytest

from apps.procurement.exceptions import ProcurementIntegrationError
from apps.procurement.services.integration import catalog_lookup


pytestmark = pytest.mark.django_db


def test_get_product_success(tenant, product):
    resolved = catalog_lookup.get_product(tenant=tenant, product_id=product.pk)
    assert resolved.pk == product.pk


def test_get_product_missing(tenant):
    import uuid
    with pytest.raises(ProcurementIntegrationError):
        catalog_lookup.get_product(tenant=tenant, product_id=uuid.uuid4())


def test_get_product_requires_tenant(product):
    with pytest.raises(ProcurementIntegrationError):
        catalog_lookup.get_product(tenant=None, product_id=product.pk)


def test_get_product_by_sku_success(tenant, product):
    resolved = catalog_lookup.get_product_by_sku(tenant=tenant, sku=product.sku)
    assert resolved.pk == product.pk


def test_get_product_by_sku_missing(tenant):
    with pytest.raises(ProcurementIntegrationError):
        catalog_lookup.get_product_by_sku(tenant=tenant, sku="NON-EXISTENT")


def test_get_product_by_sku_blank(tenant):
    with pytest.raises(ProcurementIntegrationError):
        catalog_lookup.get_product_by_sku(tenant=tenant, sku="")


def test_get_product_isolates_tenant(tenant, other_product):
    with pytest.raises(ProcurementIntegrationError):
        catalog_lookup.get_product(tenant=tenant, product_id=other_product.pk)


def test_assert_product_tenant_ok(tenant, product):
    catalog_lookup.assert_product_tenant(product, tenant)


def test_assert_product_tenant_cross_tenant(tenant, other_product):
    with pytest.raises(ProcurementIntegrationError):
        catalog_lookup.assert_product_tenant(other_product, tenant)


def test_assert_product_purchasable_ok(product):
    catalog_lookup.assert_product_purchasable(product)


def test_assert_product_purchasable_false(tenant, owner_user):
    from apps.catalog.models import Product
    p = Product.objects.create(tenant=tenant, sku="SKU-NOT-PURCH", name="No Purchase", is_purchasable=False, created_by=owner_user, updated_by=owner_user)
    with pytest.raises(ProcurementIntegrationError):
        catalog_lookup.assert_product_purchasable(p)