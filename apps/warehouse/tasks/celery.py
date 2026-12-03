from celery.schedules import crontab

from apps.warehouse.tasks.audit_retention import purge_expired_warehouse_audit
from apps.warehouse.tasks.capacity import recompute_capacity_snapshots
from apps.warehouse.tasks.cleanup import purge_soft_deleted_locations, purge_soft_deleted_warehouses


WAREHOUSE_BEAT_SCHEDULE = {
    "warehouse.cleanup.purge_soft_deleted_warehouses": {
        "task": "warehouse.cleanup.purge_soft_deleted_warehouses",
        "schedule": crontab(hour=3, minute=0),
    },
    "warehouse.cleanup.purge_soft_deleted_locations": {
        "task": "warehouse.cleanup.purge_soft_deleted_locations",
        "schedule": crontab(hour=3, minute=15),
    },
    "warehouse.capacity.recompute_snapshots": {
        "task": "warehouse.capacity.recompute_snapshots",
        "schedule": crontab(minute=0, hour="*/6"),
    },
    "warehouse.audit.purge_expired": {
        "task": "warehouse.audit.purge_expired",
        "schedule": crontab(hour=4, minute=0, day_of_week=0),
    },
}


def register_warehouse_beat_schedule(settings_module):
    beat = getattr(settings_module, "CELERY_BEAT_SCHEDULE", {}) or {}
    beat.update(WAREHOUSE_BEAT_SCHEDULE)
    settings_module.CELERY_BEAT_SCHEDULE = beat
    return beat