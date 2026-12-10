# apps/suppliers/tests/unit/test_supplier_category_model.py

__all__ = [
    "test_category_defaults",
    "test_category_slug_unique_per_tenant",
]


def test_category_defaults(supplier_category):
    assert supplier_category.is_active is True
    assert supplier_category.parent is None
    assert supplier_category.sort_order == 0


def test_category_slug_unique_per_tenant(supplier_category):
    import pytest
    from django.db import IntegrityError
    from apps.suppliers.tests.factories import SupplierCategoryFactory

    with pytest.raises(IntegrityError):
        SupplierCategoryFactory(tenant=supplier_category.tenant, slug=supplier_category.slug)