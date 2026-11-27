BEAT_SCHEDULE = {
    "inventory-reconcile-all-tenants": {"task": "inventory.reconcile_all_tenants", "schedule": "0 2 * * *"},
    "inventory-expire-due-reservations": {"task": "inventory.expire_due_reservations", "schedule": "*/15 * * * *"},
    "inventory-remind-stale-counts": {"task": "inventory.remind_stale_counts", "schedule": "0 8 * * *"},
    "inventory-prune-claimed-references": {"task": "inventory.prune_claimed_references", "schedule": "30 3 * * *"},
}

TASK_ROUTES = {
    "inventory.reconcile_tenant_balances": {"queue": "inventory"},
    "inventory.reconcile_all_tenants": {"queue": "inventory"},
    "inventory.expire_due_reservations": {"queue": "inventory"},
    "inventory.remind_stale_counts": {"queue": "inventory"},
    "inventory.prune_claimed_references": {"queue": "inventory"},
}

__all__ = ["BEAT_SCHEDULE", "TASK_ROUTES"]