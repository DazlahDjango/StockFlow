# apps/suppliers/tasks/document_scan.py

from celery import shared_task
from django.utils import timezone

from apps.suppliers.constants import SupplierAuditAction, SupplierDocumentStatus
from apps.suppliers.models import SupplierDocument
from apps.suppliers.services.audit.supplier_audit import SupplierAudit
from apps.suppliers.storage.validators import compute_checksum, detect_mime_type

__all__ = ["scan_supplier_document"]


@shared_task(bind=True, name="suppliers.tasks.document_scan.scan_supplier_document", max_retries=3, default_retry_delay=60)
def scan_supplier_document(self, *, tenant_id, document_id):
    document = SupplierDocument.objects.for_tenant_id(tenant_id).filter(pk=document_id).first()
    if document is None:
        return {"status": "not_found", "document_id": str(document_id)}
    if document.is_deleted:
        return {"status": "skipped", "reason": "deleted"}
    try:
        checksum = ""
        if document.file and hasattr(document.file, "open"):
            with document.file.open("rb") as handle:
                checksum = compute_checksum(handle)
        document.checksum = checksum or document.checksum
        document.mime_type = detect_mime_type(document.file_name, declared=document.mime_type)
        document.save(update_fields=["checksum", "mime_type", "updated_at"])
        SupplierAudit.record_document(
            document=document,
            actor=None,
            tenant=document.tenant,
            event_code=SupplierAuditAction.DOCUMENT_UPLOADED,
            metadata={"scan_completed": True, "checksum": document.checksum, "mime_type": document.mime_type},
        )
        return {"status": "ok", "document_id": str(document.pk)}
    except Exception as exc:
        raise self.retry(exc=exc)