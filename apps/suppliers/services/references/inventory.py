# apps/suppliers/services/references/inventory.py

from apps.suppliers.exceptions import SupplierNotFoundError
from apps.suppliers.models import Supplier, SupplierContact

__all__ = [
    "supplier_capabilities_for_inventory",
    "supplier_contact_for_inventory",
    "supplier_for_inventory",
]


def supplier_for_inventory(*, tenant, supplier_id):
    supplier = Supplier.objects.for_tenant(tenant).active().filter(pk=supplier_id).first()
    if supplier is None:
        raise SupplierNotFoundError(details={"supplier_id": str(supplier_id)})
    return supplier


def supplier_contact_for_inventory(*, tenant, supplier_id, contact_id=None):
    supplier = supplier_for_inventory(tenant=tenant, supplier_id=supplier_id)
    qs = SupplierContact.objects.for_tenant(tenant).active().for_supplier(supplier)
    if contact_id is not None:
        qs = qs.filter(pk=contact_id)
    else:
        qs = qs.primary()
    return qs.first()


def supplier_capabilities_for_inventory(*, tenant, supplier_id):
    supplier = supplier_for_inventory(tenant=tenant, supplier_id=supplier_id)
    return list(supplier.capabilities or [])