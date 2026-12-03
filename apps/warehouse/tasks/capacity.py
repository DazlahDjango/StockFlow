from decimal import Decimal

from celery import shared_task

from apps.warehouse.models import Warehouse, WarehouseCapacity


@shared_task(name="warehouse.capacity.recompute_snapshots")
def recompute_capacity_snapshots(tenant_id=None):
    qs = WarehouseCapacity.objects.filter(is_enabled=True, is_deleted=False)
    if tenant_id is not None:
        qs = qs.for_tenant_id(tenant_id)
    snapshots = []
    for record in qs.iterator(chunk_size=500):
        remaining = record.capacity - record.used
        ratio = Decimal("0") if record.capacity == 0 else (record.used / record.capacity)
        snapshots.append({
            "capacity_id": str(record.pk),
            "warehouse_id": str(record.warehouse_id),
            "location_id": str(record.location_id) if record.location_id else None,
            "capacity": str(record.capacity),
            "used": str(record.used),
            "remaining": str(remaining),
            "utilization_ratio": str(ratio),
        })
    return {"count": len(snapshots), "snapshots": snapshots}