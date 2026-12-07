# apps/suppliers/services/references/procurement.py

from apps.suppliers.exceptions import SupplierNotFoundError, SupplierNotPurchasableError
from apps.suppliers.models import Supplier

__all__ = [
    "assert_supplier_usable_for_procurement",
    "get_supplier_for_procurement",
    "list_suppliers_for_procurement",
]


def get_supplier_for_procurement(*, tenant, supplier_id):
    supplier = Supplier.objects.for_tenant(tenant).active().filter(pk=supplier_id).first()
    if supplier is None:
        raise SupplierNotFoundError(details={"supplier_id": str(supplier_id)})
    return supplier


def list_suppliers_for_procurement(*, tenant, filter_status=None):
    qs = Supplier.objects.for_tenant(tenant).purchasable()
    if filter_status is not None:
        qs = qs.filter(status=filter_status)
    return qs.ordered()


def assert_supplier_usable_for_procurement(*, tenant, supplier_id):
    supplier = get_supplier_for_procurement(tenant=tenant, supplier_id=supplier_id)
    if not supplier.is_purchasable:
        raise SupplierNotPurchasableError(details={"supplier_id": str(supplier_id), "status": supplier.status})
    return supplier