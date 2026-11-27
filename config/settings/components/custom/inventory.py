INVENTORY_MIDDLEWARE = "apps.inventory.middleware.WarehouseScopeMiddleware"

INVENTORY_REST_FRAMEWORK = {
    "DEFAULT_PAGINATION_CLASS": "apps.inventory.api.v1.pagination.InventoryPageNumberPagination",
    "DEFAULT_THROTTLE_CLASSES": ("apps.inventory.api.v1.throttles.InventoryUserThrottle",),
    "DEFAULT_THROTTLE_RATES": {
        "inv_user": "1000/hour",
        "inv_read": "600/minute",
        "inv_write": "120/minute",
        "inv_posting": "60/minute",
        "inv_reconciliation": "6/hour",
        "inv_export": "10/hour",
    },
    "EXCEPTION_HANDLER": "apps.inventory.api.v1.exceptions.inventory_exception_handler",
}

INVENTORY_CHANNEL_LAYERS = {
    "inventory": {
        "BACKEND": "channels_redis.core.RedisChannelLayer",
        "CONFIG": {"hosts": [("127.0.0.1", 6379)]},
    },
}

INVENTORY_CELERY = {
    "broker_url": "redis://localhost:6379/1",
    "result_backend": "redis://localhost:6379/2",
    "task_default_queue": "inventory",
    "task_routes": {
        "inventory.reconcile_tenant_balances": {"queue": "inventory"},
        "inventory.reconcile_all_tenants": {"queue": "inventory"},
        "inventory.expire_due_reservations": {"queue": "inventory"},
        "inventory.remind_stale_counts": {"queue": "inventory"},
        "inventory.prune_claimed_references": {"queue": "inventory"},
    },
    "beat_schedule": {
        "inventory-reconcile-all-tenants": {"task": "inventory.reconcile_all_tenants", "schedule": "0 2 * * *"},
        "inventory-expire-due-reservations": {"task": "inventory.expire_due_reservations", "schedule": "*/15 * * * *"},
        "inventory-remind-stale-counts": {"task": "inventory.remind_stale_counts", "schedule": "0 8 * * *"},
        "inventory-prune-claimed-references": {"task": "inventory.prune_claimed_references", "schedule": "30 3 * * *"},
    },
}

INVENTORY_RLS = {
    "session_variable": "app.tenant_id",
    "enabled_tables": [
        "inventory_stockmovementreason",
        "inventory_stockmovement",
        "inventory_stockbalance",
        "inventory_stockreservation",
        "inventory_stocktransfer",
        "inventory_stocktransferline",
        "inventory_stockadjustment",
        "inventory_stockadjustmentline",
        "inventory_stockcount",
        "inventory_stockcountline",
        "inventory_movementreference",
    ],
}

INVENTORY_WEBSOCKET = {
    "urlpatterns_module": "apps.inventory.consumers.routing",
    "group_prefix": "inventory.stock",
}