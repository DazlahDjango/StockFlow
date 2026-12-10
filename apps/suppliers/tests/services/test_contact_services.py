# apps/suppliers/tests/services/test_contact_services.py

import pytest

from apps.suppliers.exceptions import (
    SupplierContactConflictError,
    SupplierContactNotFoundError,
    SupplierContactPrimaryConflictError,
)
from apps.suppliers.services.contact import (
    create_contact,
    delete_contact,
    get_contact,
    get_primary_contact,
    list_contacts,
    mark_contact_notify,
    restore_contact,
    search_contacts,
    set_primary_contact,
    unset_primary_contact,
    update_contact,
)
from apps.suppliers.services.context import get_context

__all__ = [
    "test_create_contact_persists",
    "test_create_contact_rejects_duplicate_email",
    "test_update_contact_persists",
    "test_set_primary_contact",
    "test_set_primary_contact_rejects_second_primary",
    "test_unset_primary_contact",
    "test_delete_and_restore_contact",
    "test_mark_contact_notify",
    "test_get_primary_contact_returns_none_when_missing",
    "test_list_contacts",
    "test_search_contacts",
    "test_get_contact_raises_not_found",
]


def _ctx(actor, tenant):
    return get_context(actor=actor, tenant=tenant)


def test_create_contact_persists(actor, tenant, supplier):
    contact = create_contact(
        context=_ctx(actor, tenant),
        supplier=supplier,
        payload={"name": "New Contact", "email": "contact-new@vendor.local"},
    )
    assert contact.pk is not None
    assert contact.email == "contact-new@vendor.local"


def test_create_contact_rejects_duplicate_email(actor, tenant, supplier, supplier_contact):
    with pytest.raises(SupplierContactConflictError):
        create_contact(
            context=_ctx(actor, tenant),
            supplier=supplier,
            payload={"name": "Dup", "email": supplier_contact.email},
        )


def test_update_contact_persists(actor, tenant, supplier_contact):
    updated = update_contact(
        context=_ctx(actor, tenant_actor_tenant(supplier_contact)),
        contact=supplier_contact,
        payload={"title": "Buyer"},
    )
    updated.refresh_from_db()
    assert updated.title == "Buyer"


def test_set_primary_contact(actor, tenant, supplier, supplier_contact):
    updated = set_primary_contact(context=_ctx(actor, tenant), supplier=supplier, contact=supplier_contact)
    assert updated.is_primary is True


def test_set_primary_contact_rejects_second_primary(actor, tenant, supplier, supplier_contact):
    from apps.suppliers.tests.factories import SupplierContactFactory
    supplier_contact.is_primary = True
    supplier_contact.save()
    other = SupplierContactFactory(supplier=supplier)
    with pytest.raises(SupplierContactPrimaryConflictError):
        set_primary_contact(context=_ctx(actor, tenant), supplier=supplier, contact=other)


def test_unset_primary_contact(actor, tenant, supplier, supplier_contact):
    supplier_contact.is_primary = True
    supplier_contact.save()
    updated = unset_primary_contact(context=_ctx(actor, tenant), supplier=supplier, contact=supplier_contact)
    assert updated.is_primary is False


def test_delete_and_restore_contact(actor, tenant, supplier_contact):
    delete_contact(context=_ctx(actor, supplier_contact.tenant), contact=supplier_contact)
    supplier_contact.refresh_from_db()
    assert supplier_contact.is_deleted is True
    restored = restore_contact(context=_ctx(actor, supplier_contact.tenant), contact=supplier_contact)
    assert restored.is_deleted is False


def test_mark_contact_notify(actor, tenant, supplier_contact):
    updated = mark_contact_notify(context=_ctx(actor, supplier_contact.tenant), contact=supplier_contact, enabled=True)
    assert updated.receives_notifications is True


def test_get_primary_contact_returns_none_when_missing(actor, tenant, supplier):
    assert get_primary_contact(context=_ctx(actor, tenant), supplier=supplier) is None


def test_list_contacts(actor, tenant, supplier_contact):
    results = list_contacts(context=_ctx(actor, supplier_contact.tenant), supplier=supplier_contact.supplier)
    assert any(c.pk == supplier_contact.pk for c in results)


def test_search_contacts(actor, tenant, supplier_contact):
    results = search_contacts(context=_ctx(actor, supplier_contact.tenant), supplier=supplier_contact.supplier, term=supplier_contact.name)
    assert any(c.pk == supplier_contact.pk for c in results)


def test_get_contact_raises_not_found(actor, tenant):
    with pytest.raises(SupplierContactNotFoundError):
        get_contact(context=_ctx(actor, tenant), contact_id=999_999_999)


def tenant_actor_tenant(obj):
    return obj.tenant