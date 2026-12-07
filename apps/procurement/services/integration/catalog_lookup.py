from apps.procurement.exceptions import ProcurementIntegrationError


def get_product(*, tenant, product_id):
    if tenant is None:
        raise ProcurementIntegrationError("Tenant is required to resolve a product.")
    try:
        from apps.catalog.models import Product
    except Exception as exc:
        raise ProcurementIntegrationError("Catalog app is unavailable.", details={"error": str(exc)})
    product = Product.objects.filter(tenant=tenant, pk=product_id, is_deleted=False).first()
    if product is None:
        raise ProcurementIntegrationError("Product not found in tenant catalog.", details={"product_id": str(product_id)})
    return product


def get_product_by_sku(*, tenant, sku):
    if tenant is None:
        raise ProcurementIntegrationError("Tenant is required to resolve a product.")
    if not sku:
        raise ProcurementIntegrationError("SKU is required to resolve a product.")
    try:
        from apps.catalog.models import Product
    except Exception as exc:
        raise ProcurementIntegrationError("Catalog app is unavailable.", details={"error": str(exc)})
    product = Product.objects.filter(tenant=tenant, sku=sku, is_deleted=False).first()
    if product is None:
        raise ProcurementIntegrationError("Product not found in tenant catalog.", details={"sku": sku})
    return product


def assert_product_tenant(product, tenant):
    if product is None:
        return
    if tenant is None:
        raise ProcurementIntegrationError("Tenant is required to validate product tenancy.")
    if getattr(product, "tenant_id", None) != getattr(tenant, "pk", None):
        raise ProcurementIntegrationError("Cross-tenant product reference is not allowed.", details={"product_id": str(getattr(product, "pk", None))})
    return product


def assert_product_purchasable(product):
    if product is None:
        return
    if hasattr(product, "is_purchasable") and not product.is_purchasable:
        raise ProcurementIntegrationError("Product is not purchasable.", details={"product_id": str(getattr(product, "pk", None))})
    return product