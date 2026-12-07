from apps.procurement.exceptions import ProcurementIntegrationError


def get_warehouse(*, tenant, warehouse_id):
    if tenant is None:
        raise ProcurementIntegrationError("Tenant is required to resolve a warehouse.")
    try:
        from apps.warehouse.models import Warehouse
    except Exception as exc:
        raise ProcurementIntegrationError("Warehouse app is unavailable.", details={"error": str(exc)})
    warehouse = Warehouse.objects.filter(tenant=tenant, pk=warehouse_id, is_deleted=False).first()
    if warehouse is None:
        raise ProcurementIntegrationError("Warehouse not found in tenant.", details={"warehouse_id": str(warehouse_id)})
    return warehouse


def assert_warehouse_tenant(warehouse, tenant):
    if warehouse is None:
        return
    if tenant is None:
        raise ProcurementIntegrationError("Tenant is required to validate warehouse tenancy.")
    if getattr(warehouse, "tenant_id", None) != getattr(tenant, "pk", None):
        raise ProcurementIntegrationError("Cross-tenant warehouse reference is not allowed.", details={"warehouse_id": str(getattr(warehouse, "pk", None))})
    return warehouse


def assert_warehouse_accepts_receipts(warehouse):
    if warehouse is None:
        return
    state = getattr(warehouse, "status", None)
    if state in ("archived", "suspended"):
        raise ProcurementIntegrationError("Warehouse is not accepting receipts.", details={"warehouse_id": str(getattr(warehouse, "pk", None)), "status": state})
    return warehouse