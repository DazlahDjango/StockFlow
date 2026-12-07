# apps/suppliers/services/note/write.py

from django.db import transaction

from apps.suppliers.constants import SupplierAuditAction, SupplierNoteVisibility
from apps.suppliers.exceptions import SupplierNoteNotFoundError, SupplierNoteVisibilityDenied
from apps.suppliers.models import SupplierNote
from apps.suppliers.services.audit.supplier_audit import SupplierAudit
from apps.suppliers.services.helpers import build_supplier_snapshot
from apps.suppliers.services.note.validate import validate_note_payload, validate_note_visibility
from apps.suppliers.services.permissions import assert_can_update_supplier, assert_supplier_mutable

__all__ = [
    "change_note_visibility",
    "create_note",
    "delete_note",
    "pin_note",
    "restore_note",
    "unpin_note",
    "update_note",
]


@transaction.atomic
def create_note(*, context, supplier, payload, request=None, metadata=None):
    assert_can_update_supplier(context)
    assert_supplier_mutable(supplier)
    data = validate_note_payload(payload=payload)
    is_pinned = bool(data.pop("is_pinned", False))
    note = SupplierNote(
        tenant=context.tenant,
        supplier=supplier,
        created_by=getattr(context.actor, "user", None),
        updated_by=getattr(context.actor, "user", None),
        is_pinned=is_pinned,
        **{k: v for k, v in data.items() if hasattr(SupplierNote, k)},
    )
    note.full_clean()
    note.save()
    SupplierAudit.record_note(
        note=note,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.NOTE_CREATED,
        metadata=metadata,
        request=request or context.request,
    )
    return note


@transaction.atomic
def update_note(*, context, note, payload, request=None, metadata=None):
    assert_can_update_supplier(context)
    if note is None:
        raise SupplierNoteNotFoundError(details={"reason": "note_missing"})
    assert_supplier_mutable(note.supplier)
    before = build_supplier_snapshot(note)
    data = validate_note_payload(payload=payload, instance=note)
    for field, value in data.items():
        if hasattr(note, field):
            setattr(note, field, value)
    note.updated_by = getattr(context.actor, "user", None)
    note.full_clean()
    note.save()
    SupplierAudit.record_note(
        note=note,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.NOTE_UPDATED,
        before=before,
        metadata=metadata,
        request=request or context.request,
    )
    return note


@transaction.atomic
def delete_note(*, context, note, request=None, metadata=None):
    assert_can_update_supplier(context)
    if note is None:
        raise SupplierNoteNotFoundError(details={"reason": "note_missing"})
    before = build_supplier_snapshot(note)
    note.soft_delete(by=getattr(context.actor, "user", None))
    SupplierAudit.record_note(
        note=note,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.NOTE_DELETED,
        before=before,
        metadata=metadata,
        request=request or context.request,
    )
    return note


@transaction.atomic
def restore_note(*, context, note, request=None, metadata=None):
    assert_can_update_supplier(context)
    if note is None:
        raise SupplierNoteNotFoundError(details={"reason": "note_missing"})
    if not note.is_deleted:
        return note
    before = build_supplier_snapshot(note)
    note.restore()
    note.updated_by = getattr(context.actor, "user", None)
    note.save(update_fields=["updated_by", "updated_at"])
    SupplierAudit.record_note(
        note=note,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.NOTE_UPDATED,
        before=before,
        metadata={**(metadata or {}), "restored": True},
        request=request or context.request,
    )
    return note


@transaction.atomic
def pin_note(*, context, note, request=None, metadata=None):
    assert_can_update_supplier(context)
    if note is None:
        raise SupplierNoteNotFoundError(details={"reason": "note_missing"})
    validate_note_visibility(context=context, note=note)
    before = build_supplier_snapshot(note)
    note.is_pinned = True
    note.updated_by = getattr(context.actor, "user", None)
    note.save(update_fields=["is_pinned", "updated_by", "updated_at"])
    SupplierAudit.record_note(
        note=note,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.NOTE_UPDATED,
        before=before,
        metadata={**(metadata or {}), "is_pinned": True},
        request=request or context.request,
    )
    return note


@transaction.atomic
def unpin_note(*, context, note, request=None, metadata=None):
    assert_can_update_supplier(context)
    if note is None:
        raise SupplierNoteNotFoundError(details={"reason": "note_missing"})
    before = build_supplier_snapshot(note)
    note.is_pinned = False
    note.updated_by = getattr(context.actor, "user", None)
    note.save(update_fields=["is_pinned", "updated_by", "updated_at"])
    SupplierAudit.record_note(
        note=note,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.NOTE_UPDATED,
        before=before,
        metadata={**(metadata or {}), "is_pinned": False},
        request=request or context.request,
    )
    return note


@transaction.atomic
def change_note_visibility(*, context, note, visibility, request=None, metadata=None):
    assert_can_update_supplier(context)
    if note is None:
        raise SupplierNoteNotFoundError(details={"reason": "note_missing"})
    if visibility not in SupplierNoteVisibility.values:
        raise SupplierNoteVisibilityDenied(details={"reason": "invalid_visibility", "visibility": visibility})
    if visibility in (SupplierNoteVisibility.RESTRICTED, SupplierNoteVisibility.FINANCE):
        if not (context.is_tenant_owner or context.is_tenant_admin):
            raise SupplierNoteVisibilityDenied(details={"reason": "insufficient_role_for_visibility", "visibility": visibility})
    before = build_supplier_snapshot(note)
    note.visibility = visibility
    note.updated_by = getattr(context.actor, "user", None)
    note.save(update_fields=["visibility", "updated_by", "updated_at"])
    SupplierAudit.record_note(
        note=note,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.NOTE_UPDATED,
        before=before,
        metadata={**(metadata or {}), "visibility": visibility},
        request=request or context.request,
    )
    return note