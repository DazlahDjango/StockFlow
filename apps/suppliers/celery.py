# apps/suppliers/celery.py

from celery.schedules import crontab

__all__ = ["BEAT_SCHEDULE", "TASK_ROUTES", "QUEUE_SUPPLIERS", "register_supplier_beat"]

QUEUE_SUPPLIERS = "suppliers"
QUEUE_SUPPLIERS_IO = "suppliers_io"
QUEUE_SUPPLIERS_MAINTENANCE = "suppliers_maintenance"

TASK_ROUTES = {
    "suppliers.tasks.document_scan.*": {"queue": QUEUE_SUPPLIERS_IO},
    "suppliers.tasks.document_cleanup.*": {"queue": QUEUE_SUPPLIERS_MAINTENANCE},
    "suppliers.tasks.supplier_archive_cleanup.*": {"queue": QUEUE_SUPPLIERS_MAINTENANCE},
    "suppliers.tasks.supplier_quota_recount.*": {"queue": QUEUE_SUPPLIERS_MAINTENANCE},
    "suppliers.tasks.supplier_document_expiry.*": {"queue": QUEUE_SUPPLIERS_MAINTENANCE},
    "suppliers.tasks.supplier_import.*": {"queue": QUEUE_SUPPLIERS_IO},
    "suppliers.tasks.supplier_export.*": {"queue": QUEUE_SUPPLIERS_IO},
    "suppliers.tasks.supplier_setting_bootstrap.*": {"queue": QUEUE_SUPPLIERS_MAINTENANCE},
    "suppliers.tasks.audit_retention.*": {"queue": QUEUE_SUPPLIERS_MAINTENANCE},
}

BEAT_SCHEDULE = {
    "suppliers-document-cleanup-hourly": {
        "task": "suppliers.tasks.document_cleanup.purge_orphan_documents",
        "schedule": crontab(minute=15),
        "options": {"queue": QUEUE_SUPPLIERS_MAINTENANCE},
    },
    "suppliers-document-expiry-daily": {
        "task": "suppliers.tasks.supplier_document_expiry.expire_documents",
        "schedule": crontab(minute=0, hour=2),
        "options": {"queue": QUEUE_SUPPLIERS_MAINTENANCE},
    },
    "suppliers-archive-cleanup-daily": {
        "task": "suppliers.tasks.supplier_archive_cleanup.purge_archived_suppliers",
        "schedule": crontab(minute=30, hour=3),
        "options": {"queue": QUEUE_SUPPLIERS_MAINTENANCE},
    },
    "suppliers-quota-recount-hourly": {
        "task": "suppliers.tasks.supplier_quota_recount.recount_tenant_quotas",
        "schedule": crontab(minute=45),
        "options": {"queue": QUEUE_SUPPLIERS_MAINTENANCE},
    },
    "suppliers-audit-retention-weekly": {
        "task": "suppliers.tasks.audit_retention.purge_old_audit_events",
        "schedule": crontab(minute=0, hour=4, day_of_week=0),
        "options": {"queue": QUEUE_SUPPLIERS_MAINTENANCE},
    },
}


def register_supplier_beat(app):
    existing_beat = getattr(app.conf, "beat_schedule", None) or {}
    app.conf.beat_schedule = {**existing_beat, **BEAT_SCHEDULE}
    existing_routes = getattr(app.conf, "task_routes", None) or {}
    app.conf.task_routes = {**existing_routes, **TASK_ROUTES}
    return app