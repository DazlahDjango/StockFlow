# apps/reporting/tests/factories/providers.py
from types import SimpleNamespace

__all__ = [
    "default_accounts_data",
    "default_tenants_data",
    "default_catalog_data",
    "default_warehouse_data",
    "default_suppliers_data",
    "default_procurement_data",
    "default_inventory_data",
    "default_sales_data",
    "default_reporting_data",
    "fake_accounts",
    "fake_tenants",
    "fake_catalog",
    "fake_warehouse",
    "fake_suppliers",
    "fake_procurement",
    "fake_inventory",
    "fake_sales",
    "fake_reporting",
]


def default_accounts_data():
    return {
        "users_summary": {
            "total": 3, "active": 2, "pending": 1, "inactive": 0, "suspended": 0,
            "locked": 0, "archived": 0, "unverified": 1, "mfa_enabled": 1, "recent_joins": 1,
        },
        "mfa_summary": {
            "total_users": 3, "mfa_enabled_users": 1, "adoption_rate_pct": 33.33,
            "active_devices": 1, "stale_devices": 0, "by_type": [{"mfa_type": "totp", "count": 1}],
        },
        "audit_events": [],
        "security_events": [],
        "activity_feed": [],
        "audit_summary": {"total": 0, "security_total": 0, "top_actions": [], "top_actors": []},
    }


def default_tenants_data():
    return {
        "tenant": None,
        "tenant_settings": [],
        "audit_events": [],
        "summary": {"total": 0, "active": 0, "suspended": 0, "archived": 0, "deleted": 0},
    }


def default_catalog_data():
    return {
        "products_summary": {
            "total": 5, "active": 4, "inactive": 1, "draft": 0, "archived": 0,
            "stock_tracked": 4, "purchasable": 3, "sellable": 3,
            "missing_category": 1, "without_variants": 2, "without_images": 3, "recent": 1,
        },
        "products": [],
        "categories": [],
        "uoms": [],
        "attributes": [],
        "variants": [],
        "images": [],
    }


def default_warehouse_data():
    return {
        "warehouses": [],
        "warehouses_summary": {
            "total": 2, "draft": 0, "active": 2, "inactive": 0,
            "suspended": 0, "archived": 0, "recently_created": 0,
        },
        "capacity_utilization": [],
        "locations": [],
        "assignments": [],
        "settings": [],
        "audit_events": [],
        "audit_summary": {"total": 0},
    }


def default_suppliers_data():
    return {
        "suppliers_summary": {
            "total": 2, "draft": 0, "active": 2, "inactive": 0, "blocked": 0,
            "archived": 0, "preferred": 1, "blocked_for_procurement": 0,
            "low_risk": 2, "medium_risk": 0, "high_risk": 0, "critical_risk": 0,
            "created_last_period": 0, "updated_last_period": 0,
        },
        "documents_summary": {"total": 0, "pending": 0, "approved": 0, "rejected": 0, "expired": 0, "expiring_soon": 0, "uploaded_last_period": 0, "total_size_bytes": 0},
        "quotas_summary": {"total": 0, "total_limit": 0, "total_used": 0, "exceeded": 0, "near_capacity": 0},
        "audit_summary": {"total": 0, "security_total": 0, "top_actions": [], "top_actors": [], "target_types": []},
        "lifecycle_events": [],
        "lead_time": [],
        "fulfillment_rate": {"total_orders": 0, "fulfilled_orders": 0, "fulfillment_rate_pct": 0.0},
        "performance": [],
        "references_summary": {"total": 0, "active": 0, "fulfilled": 0, "cancelled": 0, "created_last_period": 0, "fulfilled_last_period": 0},
        "suppliers": [],
    }


def default_procurement_data():
    return {
        "orders_summary": {
            "total": 0, "draft": 0, "submitted": 0, "pending_approval": 0, "approved": 0,
            "rejected": 0, "partially_received": 0, "fully_received": 0,
            "closed": 0, "cancelled": 0, "overdue": 0, "created_last_period": 0,
            "total_value": "0",
        },
        "orders_by_status": [],
        "orders": [],
        "requests_summary": {
            "total": 0, "draft": 0, "submitted": 0, "approved": 0,
            "rejected": 0, "cancelled": 0, "converted": 0, "closed": 0,
            "pending_conversion": 0, "created_last_period": 0, "converted_last_period": 0,
        },
        "receipts_summary": {"total": 0, "draft": 0, "posted": 0, "partially_posted": 0, "cancelled": 0, "reversed": 0, "created_last_period": 0, "posted_last_period": 0, "total_quantity": "0"},
        "approvals_summary": {"total": 0, "pending": 0, "approved": 0, "rejected": 0, "escalated": 0, "withdrawn": 0, "expired": 0, "overdue": 0, "created_last_period": 0, "decided_last_period": 0, "decision_rate_pct": 0.0},
        "pipeline": {"requests": {}, "orders": {}, "receipts": {}},
        "health": {},
        "bottlenecks": {},
        "cycle_time": {},
        "dashboard_data": {"overview": {}, "pipeline": {}, "health": {}, "recent_requests": [], "recent_orders": [], "recent_receipts": [], "pending_approvals": []},
    }


def default_inventory_data():
    return {
        "balances_summary": {
            "total_balances": 10, "with_stock": 8, "out_of_stock": 2,
            "total_on_hand": "150", "total_reserved": "20", "total_available": "130",
        },
        "balances": [],
        "balances_by_warehouse": [],
        "balances_by_product": [],
        "low_stock": [],
        "available_vs_reserved": {"total_on_hand": "150", "total_reserved": "20", "total_available": "130", "reservation_rate_pct": 13.33},
        "movements_summary": {"total": 40, "inbound_count": 20, "outbound_count": 15, "neutral_count": 5, "inbound_quantity": "80", "outbound_quantity": "60"},
        "movements": [],
        "movements_by_type": [],
        "movements_by_direction": [],
        "movements_by_reference_type": [],
        "movements_by_reason": [],
        "movement_volume_by_day": [],
        "movement_volume_by_product": [],
        "movement_volume_by_warehouse": [],
        "reservations_summary": {"total": 0, "active": 0, "committed": 0, "released": 0, "expired": 0, "active_quantity": "0"},
        "transfers_summary": {"total": 0, "draft": 0, "pending": 0, "approved": 0, "in_transit": 0, "completed": 0, "cancelled": 0},
        "adjustments_summary": {"total": 0, "draft": 0, "pending_approval": 0, "approved": 0, "posted": 0, "rejected": 0, "cancelled": 0},
        "counts_summary": {"total": 0, "open": 0, "submitted": 0, "reviewed": 0, "posted": 0, "cancelled": 0},
        "reasons_summary": {"total": 0, "active": 0, "inactive": 0, "system": 0, "custom": 0},
        "references_summary": {"total": 0, "claimed": 0, "unclaimed": 0},
        "variance_summary": {"total_lines": 0, "lines_with_variance": 0, "total_positive": "0", "total_negative": "0"},
        "variance_by_product": [],
        "reconciliation_reports": [],
        "reconciliation_drift_count": {"total_reports": 0, "reports_with_drift": 0},
        "overview_summary": {},
    }


def default_sales_data():
    return {
        "orders_summary": {
            "order_count": 12, "total_amount": "1000.00", "total_discount": "10.00",
            "total_tax": "50.00", "total_quantity": "120", "total_fulfilled_quantity": "100",
            "total_dispatched_quantity": "90", "total_returned_quantity": "5",
            "by_status": {
                "draft": 1, "pending_approval": 1, "confirmed": 2, "reserved": 1,
                "fulfilled": 2, "dispatched": 2, "completed": 1, "cancelled": 1,
                "returned": 1, "on_hold": 0, "expired": 0,
            },
            "start_date": None, "end_date": None,
        },
        "orders": [],
        "orders_by_status": [],
        "orders_by_priority": [],
        "orders_by_source": [],
        "orders_by_customer": [],
        "orders_by_product": [],
        "orders_by_warehouse": [],
        "orders_by_day": [],
        "orders_by_month": [],
        "approvals_summary": {"total": 0, "not_required": 0, "pending": 0, "approved": 0, "rejected": 0, "escalated": 0},
        "cancellations_summary": {"total": 0, "requested": 0, "approved": 0, "rejected": 0, "completed": 0},
        "reservations_summary": {"total": 0, "active": 0, "partially_consumed": 0, "consumed": 0, "released": 0, "expired": 0, "cancelled": 0, "total_reserved": "0", "total_consumed": "0", "total_released": "0"},
        "reservations_by_status": [],
        "fulfilments_summary": {"total": 0, "by_status": {}, "total_required": "0", "total_fulfilled": "0"},
        "fulfilments_by_status": [],
        "dispatches_summary": {"total": 0, "by_status": {}, "total_quantity": "0"},
        "dispatches_by_status": [],
        "returns_summary": {"total": 0, "by_status": {}, "total_quantity": "0", "total_refund": "0", "total_restocked_quantity": "0", "total_written_off_quantity": "0"},
        "returns_by_status": [],
        "customers_summary": {"total": 5, "by_status": {"active": 4, "inactive": 1, "suspended": 0, "blacklisted": 0, "prospect": 0}, "new_in_period": 1, "total_credit_limit": "0", "total_credit_used": "0"},
        "availability_summary": {"total_balances": 0, "total_on_hand": "0", "total_reserved": "0", "available": "0", "out_of_stock_count": 0},
        "audit_summary": {"total": 0, "top_actions": [], "top_target_types": [], "top_actors": []},
        "audit_events": [],
    }


def default_reporting_data():
    return {
        "daily_stock_snapshots": [],
        "daily_movement_aggregates": [],
        "daily_sales_aggregates": [],
        "daily_procurement_aggregates": [],
        "daily_supplier_aggregates": [],
        "daily_warehouse_aggregates": [],
        "stock_aggregates": [],
        "movement_aggregates": [],
        "sales_aggregates": [],
        "procurement_aggregates": [],
        "supplier_aggregates": [],
        "warehouse_aggregates": [],
        "activity_feed_entries": [],
        "audit_activity_entries": [],
        "export_jobs": [],
        "saved_report_definitions": [],
        "report_runs": [],
    }


def _fake(data, mapping):
    namespace = {}
    for name, key in mapping.items():
        value = data.get(key)
        def _make(val):
            def _fn(scope, **kwargs):
                return val
            return _fn
        namespace[name] = _make(value)
    return SimpleNamespace(**namespace)


def fake_accounts(data=None):
    data = data or default_accounts_data()
    mapping = {
        "get_users_summary": "users_summary",
        "get_mfa_summary": "mfa_summary",
        "get_mfa_adoption_rate": "mfa_summary",
        "get_mfa_devices_by_type": "mfa_summary",
        "get_audit_events": "audit_events",
        "get_security_audit_events": "security_events",
        "get_activity_feed": "activity_feed",
        "get_audit_summary": "audit_summary",
    }
    return _fake(data, mapping)


def fake_tenants(data=None):
    data = data or default_tenants_data()
    mapping = {
        "get_tenant": "tenant",
        "get_tenant_settings": "tenant_settings",
        "get_tenant_audit_events": "audit_events",
        "get_tenants_summary": "summary",
    }
    return _fake(data, mapping)


def fake_catalog(data=None):
    data = data or default_catalog_data()
    mapping = {
        "get_products_summary": "products_summary",
        "get_products": "products",
        "get_categories": "categories",
        "get_uoms": "uoms",
        "get_attributes": "attributes",
        "get_variants": "variants",
        "get_images": "images",
    }
    return _fake(data, mapping)


def fake_warehouse(data=None):
    data = data or default_warehouse_data()
    mapping = {
        "get_warehouses": "warehouses",
        "get_warehouses_summary": "warehouses_summary",
        "get_capacity_utilization": "capacity_utilization",
        "get_locations": "locations",
        "get_assignments": "assignments",
        "get_warehouse_settings": "settings",
        "get_warehouse_audit_events": "audit_events",
        "get_warehouse_audit_summary": "audit_summary",
    }
    return _fake(data, mapping)


def fake_suppliers(data=None):
    data = data or default_suppliers_data()
    mapping = {
        "get_suppliers_summary": "suppliers_summary",
        "get_documents_summary": "documents_summary",
        "get_quotas_summary": "quotas_summary",
        "get_audit_summary": "audit_summary",
        "get_lifecycle_events": "lifecycle_events",
        "get_suppliers": "suppliers",
    }
    return _fake(data, mapping)


def fake_procurement(data=None):
    data = data or default_procurement_data()
    mapping = {
        "get_purchase_orders_summary": "orders_summary",
        "get_purchase_orders_by_status": "orders_by_status",
        "get_purchase_orders": "orders",
        "get_purchase_requests_summary": "requests_summary",
        "get_goods_receipts_summary": "receipts_summary",
        "get_approvals_summary": "approvals_summary",
        "get_procurement_pipeline": "pipeline",
        "get_procurement_health": "health",
        "get_procurement_bottlenecks": "bottlenecks",
        "get_procurement_dashboard_data": "dashboard_data",
        "get_procurement_cycle_time": "cycle_time",
        "get_approval_cycle_time": "cycle_time",
        "get_purchase_orders_lead_time": "cycle_time",
        "get_supplier_lead_time": "lead_time",
        "get_supplier_fulfillment_rate": "fulfillment_rate",
        "get_supplier_performance_summary": "performance",
        "get_supplier_references_summary": "references_summary",
    }
    return _fake(data, mapping)


def fake_inventory(data=None):
    data = data or default_inventory_data()
    mapping = {
        "get_balances_summary": "balances_summary",
        "get_balances": "balances",
        "get_balances_by_warehouse": "balances_by_warehouse",
        "get_balances_by_product": "balances_by_product",
        "get_low_stock_balances": "low_stock",
        "get_available_vs_reserved": "available_vs_reserved",
        "get_movements_summary": "movements_summary",
        "get_movements": "movements",
        "get_movements_by_type": "movements_by_type",
        "get_movements_by_direction": "movements_by_direction",
        "get_movements_by_reference_type": "movements_by_reference_type",
        "get_movements_by_reason": "movements_by_reason",
        "get_movement_volume_by_day": "movement_volume_by_day",
        "get_movement_volume_by_product": "movement_volume_by_product",
        "get_movement_volume_by_warehouse": "movement_volume_by_warehouse",
        "get_reservations_summary": "reservations_summary",
        "get_transfers_summary": "transfers_summary",
        "get_adjustments_summary": "adjustments_summary",
        "get_counts_summary": "counts_summary",
        "get_reasons_summary": "reasons_summary",
        "get_references_summary": "references_summary",
        "get_variance_summary": "variance_summary",
        "get_variance_by_product": "variance_by_product",
        "get_reconciliation_reports": "reconciliation_reports",
        "get_reconciliation_drift_count": "reconciliation_drift_count",
        "get_inventory_overview_summary": "overview_summary",
    }
    return _fake(data, mapping)


def fake_sales(data=None):
    data = data or default_sales_data()
    mapping = {
        "get_orders_summary": "orders_summary",
        "get_orders": "orders",
        "get_orders_by_status": "orders_by_status",
        "get_orders_by_priority": "orders_by_priority",
        "get_orders_by_source": "orders_by_source",
        "get_orders_by_customer": "orders_by_customer",
        "get_orders_by_product": "orders_by_product",
        "get_orders_by_warehouse": "orders_by_warehouse",
        "get_orders_by_day": "orders_by_day",
        "get_orders_by_month": "orders_by_month",
        "get_approvals_summary": "approvals_summary",
        "get_cancellations_summary": "cancellations_summary",
        "get_reservations_summary": "reservations_summary",
        "get_reservations_by_status": "reservations_by_status",
        "get_fulfilments_summary": "fulfilments_summary",
        "get_fulfilments_by_status": "fulfilments_by_status",
        "get_dispatches_summary": "dispatches_summary",
        "get_dispatches_by_status": "dispatches_by_status",
        "get_returns_summary": "returns_summary",
        "get_returns_by_status": "returns_by_status",
        "get_customers_summary": "customers_summary",
        "get_availability_summary": "availability_summary",
        "get_sales_audit_events": "audit_events",
        "get_sales_audit_summary": "audit_summary",
    }
    return _fake(data, mapping)


def fake_reporting(data=None):
    data = data or default_reporting_data()
    mapping = {
        "get_daily_stock_snapshots": "daily_stock_snapshots",
        "get_daily_movement_aggregates": "daily_movement_aggregates",
        "get_daily_sales_aggregates": "daily_sales_aggregates",
        "get_daily_procurement_aggregates": "daily_procurement_aggregates",
        "get_daily_supplier_aggregates": "daily_supplier_aggregates",
        "get_daily_warehouse_aggregates": "daily_warehouse_aggregates",
        "get_stock_aggregates": "stock_aggregates",
        "get_movement_aggregates": "movement_aggregates",
        "get_sales_aggregates": "sales_aggregates",
        "get_procurement_aggregates": "procurement_aggregates",
        "get_supplier_aggregates": "supplier_aggregates",
        "get_warehouse_aggregates": "warehouse_aggregates",
        "get_activity_feed_entries": "activity_feed_entries",
        "get_audit_activity_entries": "audit_activity_entries",
        "get_export_jobs": "export_jobs",
        "get_saved_report_definitions": "saved_report_definitions",
        "get_report_runs": "report_runs",
    }
    return _fake(data, mapping)