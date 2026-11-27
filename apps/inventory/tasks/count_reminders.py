from datetime import timedelta

from django.utils import timezone
from celery import shared_task

from apps.inventory.models import StockCount

__all__ = ["remind_stale_counts"]


@shared_task(name="inventory.remind_stale_counts")
def remind_stale_counts(max_age_hours=48):
    cutoff = timezone.now() - timedelta(hours=max_age_hours)
    qs = StockCount.objects.filter(status="open", opened_at__lte=cutoff)
    return {"stale_count_ids": [str(c.pk) for c in qs.iterator()]}