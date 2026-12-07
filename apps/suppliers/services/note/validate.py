# apps/suppliers/services/note/validate.py

from apps.suppliers.constants import SupplierNoteVisibility
from apps.suppliers.exceptions import (
    SupplierNoteNotFoundError,
    SupplierNoteVisibilityDenied,
    SupplierValidationError,
)
from apps.suppliers.validators import validate_note_body, validate_note_title

__all__ = ["validate_note_payload", "validate_note_visibility"]


def validate_note_payload(*, payload, instance=None):
    data = dict(payload or {})
    data["title"] = validate_note_title(data.get("title") or getattr(instance, "title", ""))
    data["body"] = validate_note_body(data.get("body") or getattr(instance, "body", ""))
    visibility = data.get("visibility") or getattr(instance, "visibility", SupplierNoteVisibility.INTERNAL)
    if visibility not in SupplierNoteVisibility.values:
        raise SupplierValidationError(details={"reason": "invalid_visibility", "visibility": visibility})
    data["visibility"] = visibility
    return data


def validate_note_visibility(*, context, note):
    if note is None:
        raise SupplierNoteNotFoundError(details={"reason": "note_missing"})
    if note.visibility == SupplierNoteVisibility.INTERNAL:
        return True
    if note.visibility == SupplierNoteVisibility.RESTRICTED:
        if context.is_tenant_owner or context.is_tenant_admin or context.has_permission("supplier.note.view_restricted"):
            return True
        raise SupplierNoteVisibilityDenied(details={"visibility": note.visibility})
    if note.visibility == SupplierNoteVisibility.FINANCE:
        if context.is_tenant_owner or context.is_tenant_admin or context.has_permission("supplier.note.view_finance"):
            return True
        raise SupplierNoteVisibilityDenied(details={"visibility": note.visibility})
    return True