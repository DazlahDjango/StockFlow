# apps/catalog/celery.py

from celery.schedules import crontab

__all__ = ["BEAT_SCHEDULE", "TASK_ROUTES"]

BEAT_SCHEDULE = {
    "catalog.cleanup_orphan_images": {
        "task": "apps.catalog.tasks.cleanup.cleanup_orphan_images",
        "schedule": crontab(hour=3, minute=0),
    },
    "catalog.audit_retention": {
        "task": "apps.catalog.tasks.audit_retention.purge_catalog_audit_events",
        "schedule": crontab(hour=4, minute=0, day_of_week=0),
    },
    "catalog.integrity_reconciliation": {
        "task": "apps.catalog.tasks.integrity.reconcile_catalog_integrity",
        "schedule": crontab(hour=2, minute=30),
    },
}

TASK_ROUTES = {
    "apps.catalog.tasks.cleanup.*": {"queue": "catalog_maintenance"},
    "apps.catalog.tasks.audit_retention.*": {"queue": "catalog_maintenance"},
    "apps.catalog.tasks.integrity.*": {"queue": "catalog_maintenance"},
}