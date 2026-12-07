# apps/suppliers/services/note/query.py

from apps.suppliers.exceptions import SupplierNoteNotFoundError, SupplierNoteVisibilityDenied
from apps.suppliers.models import SupplierNote
from apps.suppliers.services.note.validate import validate_note_visibility
from apps.suppliers.services.permissions import assert_can_view_supplier

__all__ = ["get_note", "list_notes", "list_pinned_notes", "search_notes"]


def get_note(*, context, note_id, include_deleted=False):
    assert_can_view_supplier(context)
    qs = SupplierNote.objects.for_tenant(context.tenant)
    if not include_deleted:
        qs = qs.active()
    note = qs.filter(pk=note_id).first()
    if note is None:
        raise SupplierNoteNotFoundError(details={"note_id": str(note_id)})
    validate_note_visibility(context=context, note=note)
    return note


def list_notes(*, context, supplier, include_deleted=False):
    assert_can_view_supplier(context)
    if include_deleted:
        qs = SupplierNote.objects.for_tenant(context.tenant).all_objects.filter(supplier=supplier).ordered()
    else:
        qs = SupplierNote.objects.for_tenant(context.tenant).active_for_supplier(supplier).ordered()
    notes = list(qs)
    visible = []
    for note in notes:
        try:
            validate_note_visibility(context=context, note=note)
            visible.append(note)
        except SupplierNoteVisibilityDenied:
            continue
    return visible


def list_pinned_notes(*, context, supplier):
    assert_can_view_supplier(context)
    qs = SupplierNote.objects.for_tenant(context.tenant).active_for_supplier(supplier).pinned().ordered()
    notes = list(qs)
    return [n for n in notes if _is_visible(context=context, note=n)]


def search_notes(*, context, supplier, term, limit=25):
    assert_can_view_supplier(context)
    qs = SupplierNote.objects.for_tenant(context.tenant).active_for_supplier(supplier).search_notes(term)
    results = list(qs[: max(int(limit or 25), 1)])
    return [n for n in results if _is_visible(context=context, note=n)]


def _is_visible(*, context, note):
    try:
        validate_note_visibility(context=context, note=note)
        return True
    except SupplierNoteVisibilityDenied:
        return False