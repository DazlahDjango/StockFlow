# apps/reporting/celery.py
from celery.schedules import crontab

__all__ = ["BEAT_SCHEDULE", "TASK_ROUTES"]


# apps/reporting/celery.py — patched BEAT_SCHEDULE
BEAT_SCHEDULE = {
    "reporting.snapshots.fanout_rollup_daily_stock": {
        "task": "reporting.tasks.snapshots.fanout_rollup_daily_stock",
        "schedule": crontab(hour=2, minute=0),
    },
    "reporting.snapshots.fanout_rollup_daily_movements": {
        "task": "reporting.tasks.snapshots.fanout_rollup_daily_movements",
        "schedule": crontab(hour=2, minute=10),
    },
    "reporting.snapshots.fanout_rollup_daily_sales": {
        "task": "reporting.tasks.snapshots.fanout_rollup_daily_sales",
        "schedule": crontab(hour=2, minute=20),
    },
    "reporting.snapshots.fanout_rollup_daily_procurement": {
        "task": "reporting.tasks.snapshots.fanout_rollup_daily_procurement",
        "schedule": crontab(hour=2, minute=30),
    },
    "reporting.snapshots.fanout_rollup_daily_suppliers": {
        "task": "reporting.tasks.snapshots.fanout_rollup_daily_suppliers",
        "schedule": crontab(hour=2, minute=40),
    },
    "reporting.snapshots.fanout_rollup_daily_warehouse": {
        "task": "reporting.tasks.snapshots.fanout_rollup_daily_warehouse",
        "schedule": crontab(hour=2, minute=50),
    },
    "reporting.snapshots.fanout_rollup_reconciliation": {
        "task": "reporting.tasks.snapshots.fanout_rollup_reconciliation",
        "schedule": crontab(hour=3, minute=0),
    },
    "reporting.activity.build_activity_feed": {
        "task": "reporting.tasks.activity.build_activity_feed",
        "schedule": crontab(minute=0, hour="*/1"),
    },
    "reporting.exports.cleanup_expired_exports": {
        "task": "reporting.tasks.exports.cleanup_expired_exports",
        "schedule": crontab(minute=15, hour="*/6"),
    },
    "reporting.maintenance.prune_old_snapshots": {
        "task": "reporting.tasks.maintenance.prune_old_snapshots",
        "schedule": crontab(hour=4, minute=0, day_of_week="sun"),
    },
}


TASK_ROUTES = {
    "reporting.tasks.snapshots.*": {"queue": "reporting"},
    "reporting.tasks.activity.*": {"queue": "reporting"},
    "reporting.tasks.exports.*": {"queue": "reporting"},
    "reporting.tasks.maintenance.*": {"queue": "reporting"},
}