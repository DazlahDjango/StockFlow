# apps/catalog/tasks/cleanup.py

import logging

from celery import shared_task
from django.utils import timezone

from apps.catalog.models import ProductImage

logger = logging.getLogger(__name__)

__all__ = ["cleanup_orphan_images"]


@shared_task(bind=True, name="apps.catalog.tasks.cleanup.cleanup_orphan_images", max_retries=3, default_retry_delay=60)
def cleanup_orphan_images(self, *, tenant_id=None, older_than_days=30):
    try:
        cutoff = timezone.now() - timezone.timedelta(days=older_than_days)
        qs = ProductImage.objects.filter(is_deleted=True, deleted_at__lt=cutoff, product__is_deleted=True)
        if tenant_id is not None:
            qs = qs.filter(tenant_id=tenant_id)
        total = qs.count()
        qs.delete()
        logger.info("catalog.cleanup_orphan_images completed", extra={"tenant_id": tenant_id, "deleted": total})
        return {"deleted": total}
    except Exception as exc:
        logger.exception("catalog.cleanup_orphan_images failed")
        raise self.retry(exc=exc)