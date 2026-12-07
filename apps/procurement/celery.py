BEAT_SCHEDULE = {
    "procurement-outstanding-recalculation": {
        "task": "apps.procurement.tasks.outstanding_recalc.recalculate_outstanding_orders",
        "schedule": 3600.0,
    },
    "procurement-approval-reminders": {
        "task": "apps.procurement.tasks.approval_reminders.send_approval_reminders",
        "schedule": 900.0,
    },
    "procurement-receipt-reconciliation": {
        "task": "apps.procurement.tasks.receipt_reconciliation.reconcile_receipts",
        "schedule": 3600.0,
    },
    "procurement-cleanup": {
        "task": "apps.procurement.tasks.cleanup.cleanup_expired_drafts",
        "schedule": 86400.0,
    },
}

TASK_ROUTES = {
    "apps.procurement.tasks.*": {"queue": "procurement"},
}