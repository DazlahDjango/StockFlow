# apps/suppliers/tasks/document_cleanup.py

from celery import shared_task
from django.utils import timezone

from apps.suppliers.models import SupplierDocument

__all__ = ["purge_orphan_documents"]


@shared_task(bind=True, name="suppliers.tasks.document_cleanup.purge_orphan_documents")
def purge_orphan_documents(self, *, grace_days=30):
    cutoff = timezone.now() - timezone.timedelta(days=int(grace_days))
    qs = SupplierDocument.objects.filter(is_deleted=True, deleted_at__isnull=False, deleted_at__lt=cutoff)
    purged = 0
    for document in qs.iterator():
        if document.file:
            try:
                document.file.delete(save=False)
            except Exception:
                continue
        document.delete()
        purged += 1
    return {"status": "ok", "purged": purged, "cutoff": cutoff.isoformat()}