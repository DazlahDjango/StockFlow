from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from apps.warehouse.models import Location, Warehouse


DEFAULT_RETENTION_DAYS = 30


@shared_task(name="warehouse.cleanup.purge_soft_deleted_warehouses")
def purge_soft_deleted_warehouses(retention_days=DEFAULT_RETENTION_DAYS, batch_size=500):
    cutoff = timezone.now() - timedelta(days=retention_days)
    deleted_ids = []
    qs = Warehouse.all_objects.filter(is_deleted=True, deleted_at__lt=cutoff).exclude(locations__is_deleted=False).distinct()
    for warehouse in qs.iterator(chunk_size=batch_size):
        warehouse.delete()
        deleted_ids.append(str(warehouse.pk))
    return {"purged": len(deleted_ids), "ids": deleted_ids}


@shared_task(name="warehouse.cleanup.purge_soft_deleted_locations")
def purge_soft_deleted_locations(retention_days=DEFAULT_RETENTION_DAYS, batch_size=500):
    cutoff = timezone.now() - timedelta(days=retention_days)
    qs = Location.all_objects.filter(is_deleted=True, deleted_at__lt=cutoff).exclude(children__is_deleted=False)
    deleted_count = 0
    for location in qs.iterator(chunk_size=batch_size):
        location.delete()
        deleted_count += 1
    return {"purged": deleted_count}