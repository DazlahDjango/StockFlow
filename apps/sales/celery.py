# apps/sales/celery.py

BEAT_SCHEDULE = {
    "sales.expire_reservations": {
        "task": "apps.sales.tasks.reservation_expiry.expire_due_reservations",
        "schedule": 300.0,
        "options": {"queue": "sales", "expires": 280},
    },
    "sales.expire_orders": {
        "task": "apps.sales.tasks.order_lifecycle.expire_due_orders",
        "schedule": 600.0,
        "options": {"queue": "sales", "expires": 580},
    },
    "sales.reconcile_order_state": {
        "task": "apps.sales.tasks.order_lifecycle.reconcile_order_state",
        "schedule": 1800.0,
        "options": {"queue": "sales", "expires": 1700},
    },
    "sales.audit_retention": {
        "task": "apps.sales.tasks.cleanup.purge_expired_audit",
        "schedule": 86400.0,
        "options": {"queue": "sales", "expires": 86000},
    },
}

TASK_ROUTES = {
    "apps.sales.tasks.*": {"queue": "sales"},
    "apps.sales.tasks.reservation_expiry.*": {"queue": "sales"},
    "apps.sales.tasks.order_lifecycle.*": {"queue": "sales"},
    "apps.sales.tasks.notifications.*": {"queue": "sales.notifications"},
    "apps.sales.tasks.cleanup.*": {"queue": "sales.maintenance"},
}