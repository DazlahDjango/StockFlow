from datetime import timedelta

from django.utils import timezone
from celery import shared_task

from apps.inventory.models import MovementReference

__all__ = ["prune_claimed_references"]


@shared_task(name="inventory.prune_claimed_references")
def prune_claimed_references(retention_days=30):
    cutoff = timezone.now() - timedelta(days=retention_days)
    qs = MovementReference.objects.filter(claimed_at__isnull=False, claimed_at__lte=cutoff, is_deleted=False)
    count = qs.count()
    qs.update(is_deleted=True, deleted_at=timezone.now())
    return {"pruned": count}