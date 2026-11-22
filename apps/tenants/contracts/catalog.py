from .registry import register_contract


def _assert_catalog_contract():
    from apps.catalog.models import Product
    assert hasattr(Product, "tenant_id"), "Product must be tenant-scoped."
    assert Product._meta.get_field("tenant").remote_field.model._meta.label_lower == "tenants.tenant", "Product.tenant must point at tenants.Tenant"


register_contract("catalog", description="...", assertions=_assert_catalog_contract)