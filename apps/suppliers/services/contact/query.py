# apps/suppliers/services/contact/query.py

from apps.suppliers.exceptions import SupplierContactNotFoundError
from apps.suppliers.models import SupplierContact
from apps.suppliers.services.permissions import assert_can_view_supplier

__all__ = [
    "get_contact",
    "get_primary_contact",
    "list_contacts",
    "list_primary_contacts",
    "search_contacts",
]


def get_contact(*, context, contact_id, include_deleted=False):
    assert_can_view_supplier(context)
    qs = SupplierContact.objects.for_tenant(context.tenant)
    if not include_deleted:
        qs = qs.active()
    contact = qs.filter(pk=contact_id).first()
    if contact is None:
        raise SupplierContactNotFoundError(details={"contact_id": str(contact_id)})
    return contact


def get_primary_contact(*, context, supplier):
    assert_can_view_supplier(context)
    if supplier is None:
        raise SupplierContactNotFoundError(details={"reason": "supplier_required"})
    return SupplierContact.objects.for_tenant(context.tenant).active_for_supplier(supplier).primary().first()


def list_contacts(*, context, supplier, include_deleted=False):
    assert_can_view_supplier(context)
    qs = SupplierContact.objects.for_tenant(context.tenant).for_supplier(supplier)
    if include_deleted:
        qs = qs.all_objects.filter(supplier=supplier)
    return qs.ordered()


def list_primary_contacts(*, context, supplier):
    assert_can_view_supplier(context)
    return SupplierContact.objects.for_tenant(context.tenant).active_for_supplier(supplier).primary().ordered()


def search_contacts(*, context, supplier, term, limit=25):
    assert_can_view_supplier(context)
    qs = SupplierContact.objects.for_tenant(context.tenant).active_for_supplier(supplier).search_contacts(term)
    return list(qs[: max(int(limit or 25), 1)])