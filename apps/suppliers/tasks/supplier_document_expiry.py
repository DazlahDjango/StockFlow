# apps/suppliers/tasks/supplier_document_expiry.py

from celery import shared_task
from django.utils import timezone

from apps.suppliers.constants import SupplierAuditAction, SupplierDocumentStatus
from apps.suppliers.models import SupplierDocument
from apps.suppliers.services.audit.supplier_audit import SupplierAudit

__all__ = ["expire_documents"]


@shared_task(bind=True, name="suppliers.tasks.supplier_document_expiry.expire_documents")
def expire_documents(self):
    today = timezone.now().date()
    expired = SupplierDocument.objects.filter(
        status=SupplierDocumentStatus.APPROVED,
        expires_at__isnull=False,
        expires_at__lt=today,
        is_deleted=False,
    )
    count = 0
    for document in expired.iterator():
        document.status = SupplierDocumentStatus.EXPIRED
        document.is_verified = False
        document.save(update_fields=["status", "is_verified", "updated_at"])
        SupplierAudit.record_document(
            document=document,
            actor=None,
            tenant=document.tenant,
            event_code=SupplierAuditAction.DOCUMENT_REJECTED,
            metadata={"auto_expired": True},
        )
        count += 1
    return {"status": "ok", "expired": count}