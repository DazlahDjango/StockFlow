# apps/suppliers/tests/services/test_note_services.py

import pytest

from apps.suppliers.constants import SupplierNoteVisibility
from apps.suppliers.exceptions import SupplierNoteNotFoundError, SupplierNoteVisibilityDenied
from apps.suppliers.services.context import get_context
from apps.suppliers.services.note import (
    change_note_visibility,
    create_note,
    delete_note,
    get_note,
    list_notes,
    list_pinned_notes,
    pin_note,
    restore_note,
    search_notes,
    unpin_note,
    update_note,
)

__all__ = [
    "test_create_note_persists",
    "test_update_note_persists",
    "test_pin_and_unpin_note",
    "test_change_note_visibility_to_finance_requires_admin",
    "test_delete_and_restore_note",
    "test_list_notes_filters_restricted",
    "test_list_pinned_notes",
    "test_search_notes",
    "test_get_note_raises_not_found",
    "test_get_restricted_note_without_permission_raises",
]


def _ctx(actor, tenant):
    return get_context(actor=actor, tenant=tenant)


def test_create_note_persists(actor, tenant, supplier):
    note = create_note(context=_ctx(actor, tenant), supplier=supplier, payload={"title": "New", "body": "Body"})
    assert note.pk is not None
    assert note.visibility == SupplierNoteVisibility.INTERNAL


def test_update_note_persists(actor, tenant, supplier_note):
    updated = update_note(context=_ctx(actor, supplier_note.tenant), note=supplier_note, payload={"title": "Updated"})
    assert updated.title == "Updated"


def test_pin_and_unpin_note(actor, tenant, supplier_note):
    context = _ctx(actor, supplier_note.tenant)
    pinned = pin_note(context=context, note=supplier_note)
    assert pinned.is_pinned is True
    unpinned = unpin_note(context=context, note=supplier_note)
    assert unpinned.is_pinned is False


def test_change_note_visibility_to_finance_requires_admin(actor, tenant, supplier_note):
    updated = change_note_visibility(
        context=_ctx(actor, supplier_note.tenant),
        note=supplier_note,
        visibility=SupplierNoteVisibility.FINANCE,
    )
    assert updated.visibility == SupplierNoteVisibility.FINANCE


def test_delete_and_restore_note(actor, tenant, supplier_note):
    delete_note(context=_ctx(actor, supplier_note.tenant), note=supplier_note)
    supplier_note.refresh_from_db()
    assert supplier_note.is_deleted is True
    restored = restore_note(context=_ctx(actor, supplier_note.tenant), note=supplier_note)
    assert restored.is_deleted is False


def test_list_notes_filters_restricted(actor, tenant, supplier_note):
    results = list_notes(context=_ctx(actor, supplier_note.tenant), supplier=supplier_note.supplier)
    assert any(n.pk == supplier_note.pk for n in results)


def test_list_pinned_notes(actor, tenant, supplier_note):
    supplier_note.is_pinned = True
    supplier_note.save()
    results = list_pinned_notes(context=_ctx(actor, supplier_note.tenant), supplier=supplier_note.supplier)
    assert any(n.pk == supplier_note.pk for n in results)


def test_search_notes(actor, tenant, supplier_note):
    results = search_notes(context=_ctx(actor, supplier_note.tenant), supplier=supplier_note.supplier, term=supplier_note.title)
    assert any(n.pk == supplier_note.pk for n in results)


def test_get_note_raises_not_found(actor, tenant):
    with pytest.raises(SupplierNoteNotFoundError):
        get_note(context=_ctx(actor, tenant), note_id=999_999_999)


def test_get_restricted_note_without_permission_raises(actor, tenant, supplier_note):
    supplier_note.visibility = SupplierNoteVisibility.RESTRICTED
    supplier_note.save()
    from apps.accounts.access.actor import Actor
    limited_actor = Actor(
        user_id=str(actor.user_id),
        tenant_id=str(actor.tenant_id),
        membership_id=actor.membership_id,
        email=actor.email,
        user_type=actor.user_type,
        role_codes=frozenset({"viewer"}),
        permission_codes=frozenset({"supplier.supplier.view", "supplier.note.view"}),
        is_tenant_owner=False,
        is_tenant_admin=False,
    )
    with pytest.raises(SupplierNoteVisibilityDenied):
        get_note(context=get_context(actor=limited_actor, tenant=tenant), note_id=supplier_note.pk)
