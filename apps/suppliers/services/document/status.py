# apps/suppliers/services/document/status.py

from django.db import transaction
from django.utils import timezone

from apps.suppliers.constants import SupplierAuditAction, SupplierDocumentStatus
from apps.suppliers.exceptions import SupplierDocumentNotFoundError
from apps.suppliers.services.audit.supplier_audit import SupplierAudit
from apps.suppliers.services.document.validate import validate_document_status_transition
from apps.suppliers.services.helpers import build_supplier_snapshot
from apps.suppliers.services.permissions import assert_can_update_supplier

__all__ = [
    "approve_document",
    "expire_document",
    "reject_document",
    "verify_document",
]


@transaction.atomic
def approve_document(*, context, document, request=None, metadata=None):
    assert_can_update_supplier(context)
    if document is None:
        raise SupplierDocumentNotFoundError(details={"reason": "document_missing"})
    validate_document_status_transition(document=document, target_status=SupplierDocumentStatus.APPROVED)
    before = build_supplier_snapshot(document)
    document.status = SupplierDocumentStatus.APPROVED
    document.is_verified = True
    document.verified_at = timezone.now()
    document.verified_by = getattr(context.actor, "user", None)
    document.rejection_reason = ""
    document.updated_by = getattr(context.actor, "user", None)
    document.save(update_fields=["status", "is_verified", "verified_at", "verified_by", "rejection_reason", "updated_by", "updated_at"])
    SupplierAudit.record_document(
        document=document,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.DOCUMENT_APPROVED,
        before=before,
        metadata=metadata,
        request=request or context.request,
    )
    return document


@transaction.atomic
def reject_document(*, context, document, reason, request=None, metadata=None):
    assert_can_update_supplier(context)
    if document is None:
        raise SupplierDocumentNotFoundError(details={"reason": "document_missing"})
    validate_document_status_transition(document=document, target_status=SupplierDocumentStatus.REJECTED)
    before = build_supplier_snapshot(document)
    document.status = SupplierDocumentStatus.REJECTED
    document.is_verified = False
    document.verified_at = None
    document.verified_by = None
    document.rejection_reason = str(reason or "").strip()
    document.updated_by = getattr(context.actor, "user", None)
    document.save(update_fields=["status", "is_verified", "verified_at", "verified_by", "rejection_reason", "updated_by", "updated_at"])
    SupplierAudit.record_document(
        document=document,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.DOCUMENT_REJECTED,
        before=before,
        metadata={**(metadata or {}), "reason": document.rejection_reason},
        request=request or context.request,
    )
    return document


@transaction.atomic
def expire_document(*, context, document, request=None, metadata=None):
    assert_can_update_supplier(context)
    if document is None:
        raise SupplierDocumentNotFoundError(details={"reason": "document_missing"})
    validate_document_status_transition(document=document, target_status=SupplierDocumentStatus.EXPIRED)
    before = build_supplier_snapshot(document)
    document.status = SupplierDocumentStatus.EXPIRED
    document.is_verified = False
    document.updated_by = getattr(context.actor, "user", None)
    document.save(update_fields=["status", "is_verified", "updated_by", "updated_at"])
    SupplierAudit.record_document(
        document=document,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.DOCUMENT_REJECTED,
        before=before,
        metadata={**(metadata or {}), "expired": True},
        request=request or context.request,
    )
    return document


@transaction.atomic
def verify_document(*, context, document, request=None, metadata=None):
    assert_can_update_supplier(context)
    if document is None:
        raise SupplierDocumentNotFoundError(details={"reason": "document_missing"})
    before = build_supplier_snapshot(document)
    document.is_verified = True
    document.verified_at = timezone.now()
    document.verified_by = getattr(context.actor, "user", None)
    document.updated_by = getattr(context.actor, "user", None)
    document.save(update_fields=["is_verified", "verified_at", "verified_by", "updated_by", "updated_at"])
    SupplierAudit.record_document(
        document=document,
        actor=getattr(context.actor, "user", None),
        tenant=context.tenant,
        event_code=SupplierAuditAction.DOCUMENT_APPROVED,
        before=before,
        metadata={**(metadata or {}), "verified": True},
        request=request or context.request,
    )
    return document