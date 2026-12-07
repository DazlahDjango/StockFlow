from apps.procurement.exceptions import ProcurementIntegrationError


def get_supplier(*, tenant, supplier_id):
    if tenant is None:
        raise ProcurementIntegrationError("Tenant is required to resolve a supplier.")
    try:
        from apps.suppliers.models import Supplier
    except Exception as exc:
        raise ProcurementIntegrationError("Supplier app is unavailable.", details={"error": str(exc)})
    supplier = Supplier.objects.filter(tenant=tenant, pk=supplier_id, is_deleted=False).first()
    if supplier is None:
        raise ProcurementIntegrationError("Supplier not found in tenant.", details={"supplier_id": str(supplier_id)})
    return supplier


def assert_supplier_tenant(supplier, tenant):
    if supplier is None:
        return
    if tenant is None:
        raise ProcurementIntegrationError("Tenant is required to validate supplier tenancy.")
    if getattr(supplier, "tenant_id", None) != getattr(tenant, "pk", None):
        raise ProcurementIntegrationError("Cross-tenant supplier reference is not allowed.", details={"supplier_id": str(getattr(supplier, "pk", None))})
    return supplier


def assert_supplier_active(supplier):
    if supplier is None:
        return
    state = getattr(supplier, "status", None)
    if state in ("inactive", "archived"):
        raise ProcurementIntegrationError("Supplier is not active.", details={"supplier_id": str(getattr(supplier, "pk", None)), "status": state})
    return supplier