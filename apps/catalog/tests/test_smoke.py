# apps/catalog/tests/test_smoke.py

from apps.catalog.models import Category, Product, ProductVariant


def test_category_factory(category):
    assert category.pk is not None
    assert category.tenant_id is not None
    assert category.is_deleted is False
    assert category.depth == 0
    assert category.path.endswith(f"{category.pk}/")


def test_product_factory(product):
    assert product.pk is not None
    assert product.sku.startswith("SKU-")
    assert product.tenant_id is not None


def test_variant_factory(variant):
    assert variant.pk is not None
    assert variant.product_id is not None
    assert variant.tenant_id == variant.product.tenant_id


def test_two_tenants_isolated(two_tenants):
    tenant_a, tenant_b = two_tenants
    assert tenant_a.pk != tenant_b.pk
    assert Category.objects.for_tenant(tenant_a).count() == 0
    assert Product.objects.for_tenant(tenant_a).count() == 0