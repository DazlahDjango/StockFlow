# apps/suppliers/services/address/query.py

from apps.suppliers.exceptions import SupplierAddressNotFoundError
from apps.suppliers.models import SupplierAddress
from apps.suppliers.services.permissions import assert_can_view_supplier

__all__ = [
    "get_address",
    "get_default_address",
    "list_addresses",
    "list_default_addresses",
    "search_addresses",
]


def get_address(*, context, address_id, include_deleted=False):
    assert_can_view_supplier(context)
    qs = SupplierAddress.objects.for_tenant(context.tenant)
    if not include_deleted:
        qs = qs.active()
    address = qs.filter(pk=address_id).first()
    if address is None:
        raise SupplierAddressNotFoundError(details={"address_id": str(address_id)})
    return address


def get_default_address(*, context, supplier, address_type):
    assert_can_view_supplier(context)
    if supplier is None:
        raise SupplierAddressNotFoundError(details={"reason": "supplier_required"})
    return SupplierAddress.objects.for_tenant(context.tenant).active_for_supplier(supplier).default_for_type(address_type).first()


def list_addresses(*, context, supplier, include_deleted=False):
    assert_can_view_supplier(context)
    if include_deleted:
        return SupplierAddress.objects.for_tenant(context.tenant).all_objects.filter(supplier=supplier).ordered()
    return SupplierAddress.objects.for_tenant(context.tenant).active_for_supplier(supplier).ordered()


def list_default_addresses(*, context, supplier):
    assert_can_view_supplier(context)
    return SupplierAddress.objects.for_tenant(context.tenant).active_for_supplier(supplier).defaults().ordered()


def search_addresses(*, context, supplier, term, limit=25):
    assert_can_view_supplier(context)
    qs = SupplierAddress.objects.for_tenant(context.tenant).active_for_supplier(supplier).search_addresses(term)
    return list(qs[: max(int(limit or 25), 1)])