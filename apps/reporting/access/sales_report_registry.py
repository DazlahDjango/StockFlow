from apps.reporting.access.report_registry import ReportDefinition, ReportRegistry

__all__ = ["SALES_REPORT_REGISTRY", "register_sales_report_definitions"]
SALES_REPORT_REGISTRY = {
    "sales.orders.list": ReportDefinition(key="sales.orders.list", permission="sales.order.view", provider="apps.reporting.services.data.sales:get_orders", warehouse_scope=True, label="Sales orders", category="sales", description="List of sales orders"),
    "sales.orders.by_status": ReportDefinition(key="sales.orders.by_status", permission="sales.order.view", provider="apps.reporting.services.data.sales:get_orders_by_status", warehouse_scope=True, label="Orders by status", category="sales", description="Order counts grouped by status"),
    "sales.orders.by_priority": ReportDefinition(key="sales.orders.by_priority", permission="sales.order.view", provider="apps.reporting.services.data.sales:get_orders_by_priority", warehouse_scope=True, label="Orders by priority", category="sales", description="Order counts grouped by priority"),
    "sales.orders.by_source": ReportDefinition(key="sales.orders.by_source", permission="sales.order.view", provider="apps.reporting.services.data.sales:get_orders_by_source", warehouse_scope=True, label="Orders by source", category="sales", description="Order counts grouped by source"),
    "sales.orders.by_customer": ReportDefinition(key="sales.orders.by_customer", permission="sales.order.view", provider="apps.reporting.services.data.sales:get_orders_by_customer", warehouse_scope=True, label="Orders by customer", category="sales", description="Order totals grouped by customer"),
    "sales.orders.by_product": ReportDefinition(key="sales.orders.by_product", permission="sales.order.view", provider="apps.reporting.services.data.sales:get_orders_by_product", warehouse_scope=True, label="Orders by product", category="sales", description="Order line totals grouped by product"),
    "sales.orders.by_warehouse": ReportDefinition(key="sales.orders.by_warehouse", permission="sales.order.view", provider="apps.reporting.services.data.sales:get_orders_by_warehouse", warehouse_scope=True, label="Orders by warehouse", category="sales", description="Order totals grouped by warehouse"),
    "sales.orders.summary": ReportDefinition(key="sales.orders.summary", permission="sales.order.view", provider="apps.reporting.services.data.sales:get_orders_summary", warehouse_scope=True, label="Orders summary", category="sales", description="Aggregated order KPIs by status"),
    "sales.orders.by_day": ReportDefinition(key="sales.orders.by_day", permission="sales.order.view", provider="apps.reporting.services.data.sales:get_orders_by_day", warehouse_scope=True, label="Orders by day", category="sales", description="Order counts and totals bucketed by day"),
    "sales.orders.by_month": ReportDefinition(key="sales.orders.by_month", permission="sales.order.view", provider="apps.reporting.services.data.sales:get_orders_by_month", warehouse_scope=True, label="Orders by month", category="sales", description="Order counts and totals bucketed by month"),
    "sales.orders.open": ReportDefinition(key="sales.orders.open", permission="sales.order.view", provider="apps.reporting.services.data.sales:get_open_orders", warehouse_scope=True, label="Open orders", category="sales", description="Orders currently in flight"),
    "sales.orders.overdue": ReportDefinition(key="sales.orders.overdue", permission="sales.order.view", provider="apps.reporting.services.data.sales:get_overdue_orders", warehouse_scope=True, label="Overdue orders", category="sales", description="Orders past their expected dispatch date"),
    "sales.orders.pending_approval": ReportDefinition(key="sales.orders.pending_approval", permission="sales.order.view", provider="apps.reporting.services.data.sales:get_pending_approval_orders", warehouse_scope=True, label="Pending approval orders", category="sales", description="Orders awaiting approval decisions"),
    "sales.orders.on_hold": ReportDefinition(key="sales.orders.on_hold", permission="sales.order.view", provider="apps.reporting.services.data.sales:get_on_hold_orders", warehouse_scope=True, label="Orders on hold", category="sales", description="Orders currently on hold"),
    "sales.orders.expiring": ReportDefinition(key="sales.orders.expiring", permission="sales.order.view", provider="apps.reporting.services.data.sales:get_expiring_orders", warehouse_scope=True, label="Expiring orders", category="sales", description="Orders expiring within the horizon"),

    # -----------------------------------------------------------------------
    # Approvals
    # -----------------------------------------------------------------------
    "sales.approvals.list": ReportDefinition(key="sales.approvals.list", permission="sales.order.view", provider="apps.reporting.services.data.sales:get_approvals", warehouse_scope=True, label="Approvals", category="sales", description="Order approval queue"),
    "sales.approvals.pending": ReportDefinition(key="sales.approvals.pending", permission="sales.order.view", provider="apps.reporting.services.data.sales:get_approvals_pending", warehouse_scope=True, label="Pending approvals", category="sales", description="Orders waiting for approval"),
    "sales.approvals.summary": ReportDefinition(key="sales.approvals.summary", permission="sales.order.view", provider="apps.reporting.services.data.sales:get_approvals_summary", warehouse_scope=True, label="Approvals summary", category="sales", description="Approval counts by approval status"),

    # -----------------------------------------------------------------------
    # Cancellations
    # -----------------------------------------------------------------------
    "sales.cancellations.list": ReportDefinition(key="sales.cancellations.list", permission="sales.order.view", provider="apps.reporting.services.data.sales:get_cancellations", warehouse_scope=True, label="Cancellations", category="sales", description="Cancellation requests and outcomes"),
    "sales.cancellations.by_reason": ReportDefinition(key="sales.cancellations.by_reason", permission="sales.order.view", provider="apps.reporting.services.data.sales:get_cancellations_by_reason", warehouse_scope=True, label="Cancellations by reason", category="sales", description="Cancellation counts grouped by reason"),
    "sales.cancellations.summary": ReportDefinition(key="sales.cancellations.summary", permission="sales.order.view", provider="apps.reporting.services.data.sales:get_cancellations_summary", warehouse_scope=True, label="Cancellations summary", category="sales", description="Cancellation counts by status"),

    # -----------------------------------------------------------------------
    # Availability
    # -----------------------------------------------------------------------
    "sales.availability.list": ReportDefinition(key="sales.availability.list", permission="sales.report.view", provider="apps.reporting.services.data.sales:get_availability_snapshots", warehouse_scope=True, label="Availability snapshots", category="sales", description="Stock balance availability snapshots"),
    "sales.availability.summary": ReportDefinition(key="sales.availability.summary", permission="sales.report.view", provider="apps.reporting.services.data.sales:get_availability_summary", warehouse_scope=True, label="Availability summary", category="sales", description="Aggregated availability totals"),

    # -----------------------------------------------------------------------
    # Reservations
    # -----------------------------------------------------------------------
    "sales.reservations.list": ReportDefinition(key="sales.reservations.list", permission="sales.reservation.view", provider="apps.reporting.services.data.sales:get_reservations", warehouse_scope=True, label="Reservations", category="sales", description="Sales reservations"),
    "sales.reservations.active": ReportDefinition(key="sales.reservations.active", permission="sales.reservation.view", provider="apps.reporting.services.data.sales:get_reservations_active", warehouse_scope=True, label="Active reservations", category="sales", description="Reservations currently active"),
    "sales.reservations.expiring": ReportDefinition(key="sales.reservations.expiring", permission="sales.reservation.view", provider="apps.reporting.services.data.sales:get_reservations_expiring", warehouse_scope=True, label="Expiring reservations", category="sales", description="Reservations expiring soon"),
    "sales.reservations.by_product": ReportDefinition(key="sales.reservations.by_product", permission="sales.reservation.view", provider="apps.reporting.services.data.sales:get_reservations_by_product", warehouse_scope=True, label="Reservations by product", category="sales", description="Reservation totals grouped by product"),
    "sales.reservations.summary": ReportDefinition(key="sales.reservations.summary", permission="sales.reservation.view", provider="apps.reporting.services.data.sales:get_reservations_summary", warehouse_scope=True, label="Reservations summary", category="sales", description="Reservation counts by status"),

    # -----------------------------------------------------------------------
    # Fulfilments
    # -----------------------------------------------------------------------
    "sales.fulfilments.list": ReportDefinition(key="sales.fulfilments.list", permission="sales.fulfilment.view", provider="apps.reporting.services.data.sales:get_fulfilments", warehouse_scope=True, label="Fulfilments", category="sales", description="Sales fulfilments"),
    "sales.fulfilments.by_status": ReportDefinition(key="sales.fulfilments.by_status", permission="sales.fulfilment.view", provider="apps.reporting.services.data.sales:get_fulfilments_by_status", warehouse_scope=True, label="Fulfilments by status", category="sales", description="Fulfilment counts grouped by status"),
    "sales.fulfilments.summary": ReportDefinition(key="sales.fulfilments.summary", permission="sales.fulfilment.view", provider="apps.reporting.services.data.sales:get_fulfilments_summary", warehouse_scope=True, label="Fulfilments summary", category="sales", description="Fulfilment KPIs and statuses"),

    # -----------------------------------------------------------------------
    # Dispatches
    # -----------------------------------------------------------------------
    "sales.dispatches.list": ReportDefinition(key="sales.dispatches.list", permission="sales.dispatch.view", provider="apps.reporting.services.data.sales:get_dispatches", warehouse_scope=True, label="Dispatches", category="sales", description="Outbound dispatches"),
    "sales.dispatches.by_status": ReportDefinition(key="sales.dispatches.by_status", permission="sales.dispatch.view", provider="apps.reporting.services.data.sales:get_dispatches_by_status", warehouse_scope=True, label="Dispatches by status", category="sales", description="Dispatch counts grouped by status"),
    "sales.dispatches.by_carrier": ReportDefinition(key="sales.dispatches.by_carrier", permission="sales.dispatch.view", provider="apps.reporting.services.data.sales:get_dispatches_by_carrier", warehouse_scope=True, label="Dispatches by carrier", category="sales", description="Dispatch totals grouped by carrier"),
    "sales.dispatches.summary": ReportDefinition(key="sales.dispatches.summary", permission="sales.dispatch.view", provider="apps.reporting.services.data.sales:get_dispatches_summary", warehouse_scope=True, label="Dispatches summary", category="sales", description="Dispatch KPIs and statuses"),

    # -----------------------------------------------------------------------
    # Returns
    # -----------------------------------------------------------------------
    "sales.returns.list": ReportDefinition(key="sales.returns.list", permission="sales.return.view", provider="apps.reporting.services.data.sales:get_returns", warehouse_scope=True, label="Returns", category="sales", description="Sales return orders"),
    "sales.returns.by_status": ReportDefinition(key="sales.returns.by_status", permission="sales.return.view", provider="apps.reporting.services.data.sales:get_returns_by_status", warehouse_scope=True, label="Returns by status", category="sales", description="Return counts grouped by status"),
    "sales.returns.by_reason": ReportDefinition(key="sales.returns.by_reason", permission="sales.return.view", provider="apps.reporting.services.data.sales:get_returns_by_reason", warehouse_scope=True, label="Returns by reason", category="sales", description="Return counts grouped by reason"),
    "sales.returns.by_disposition": ReportDefinition(key="sales.returns.by_disposition", permission="sales.return.view", provider="apps.reporting.services.data.sales:get_returns_by_disposition", warehouse_scope=True, label="Returns by disposition", category="sales", description="Return line totals grouped by disposition"),
    "sales.returns.summary": ReportDefinition(key="sales.returns.summary", permission="sales.return.view", provider="apps.reporting.services.data.sales:get_returns_summary", warehouse_scope=True, label="Returns summary", category="sales", description="Return KPIs and statuses"),

    # -----------------------------------------------------------------------
    # Customers
    # -----------------------------------------------------------------------
    "sales.customers.list": ReportDefinition(key="sales.customers.list", permission="sales.customer.view", provider="apps.reporting.services.data.sales:get_customers", warehouse_scope=False, label="Customers", category="sales", description="Customer directory"),
    "sales.customers.by_status": ReportDefinition(key="sales.customers.by_status", permission="sales.customer.view", provider="apps.reporting.services.data.sales:get_customers_by_status", warehouse_scope=False, label="Customers by status", category="sales", description="Customer counts grouped by status"),
    "sales.customers.by_tier": ReportDefinition(key="sales.customers.by_tier", permission="sales.customer.view", provider="apps.reporting.services.data.sales:get_customers_by_tier", warehouse_scope=False, label="Customers by tier", category="sales", description="Customer counts grouped by tier"),
    "sales.customers.by_type": ReportDefinition(key="sales.customers.by_type", permission="sales.customer.view", provider="apps.reporting.services.data.sales:get_customers_by_type", warehouse_scope=False, label="Customers by type", category="sales", description="Customer counts grouped by customer type"),
    "sales.customers.credit_usage": ReportDefinition(key="sales.customers.credit_usage", permission="sales.customer.view", provider="apps.reporting.services.data.sales:get_customers_credit_usage", warehouse_scope=False, label="Customer credit usage", category="sales", description="Customer credit utilization ranking"),
    "sales.customers.top_value": ReportDefinition(key="sales.customers.top_value", permission="sales.customer.view", provider="apps.reporting.services.data.sales:get_customers_top_value", warehouse_scope=False, label="Top customers by value", category="sales", description="Top customers by total order value"),
    "sales.customers.aging": ReportDefinition(key="sales.customers.aging", permission="sales.customer.view", provider="apps.reporting.services.data.sales:get_customers_aging", warehouse_scope=False, label="Customer aging report", category="sales", description="Balance-due aging buckets"),
    "sales.customers.new": ReportDefinition(key="sales.customers.new", permission="sales.customer.view", provider="apps.reporting.services.data.sales:get_customers_new", warehouse_scope=False, label="New customers", category="sales", description="Customers created in period"),
    "sales.customers.summary": ReportDefinition(key="sales.customers.summary", permission="sales.customer.view", provider="apps.reporting.services.data.sales:get_customers_summary", warehouse_scope=False, label="Customers summary", category="sales", description="Customer KPIs"),

    # -----------------------------------------------------------------------
    # Notes
    # -----------------------------------------------------------------------
    "sales.notes.list": ReportDefinition(key="sales.notes.list", permission="sales.note.view", provider="apps.reporting.services.data.sales:get_notes", warehouse_scope=False, label="Sales notes", category="sales", description="Sales notes across orders and customers"),
    "sales.notes.by_type": ReportDefinition(key="sales.notes.by_type", permission="sales.note.view", provider="apps.reporting.services.data.sales:get_notes_by_type", warehouse_scope=False, label="Notes by type", category="sales", description="Notes grouped by note type"),
    "sales.notes.summary": ReportDefinition(key="sales.notes.summary", permission="sales.note.view", provider="apps.reporting.services.data.sales:get_notes_summary", warehouse_scope=False, label="Notes summary", category="sales", description="Note counts by type and status"),

    # -----------------------------------------------------------------------
    # Policies
    # -----------------------------------------------------------------------
    "sales.policies.list": ReportDefinition(key="sales.policies.list", permission="sales.policy.view", provider="apps.reporting.services.data.sales:get_policies", warehouse_scope=False, label="Sales policies", category="sales", description="Sales policy definitions"),
    "sales.policies.summary": ReportDefinition(key="sales.policies.summary", permission="sales.policy.view", provider="apps.reporting.services.data.sales:get_policies_summary", warehouse_scope=False, label="Policies summary", category="sales", description="Policy enablement counts"),

    # -----------------------------------------------------------------------
    # Audit
    # -----------------------------------------------------------------------
    "sales.audit.events": ReportDefinition(key="sales.audit.events", permission="sales.report.view", provider="apps.reporting.services.data.sales:get_sales_audit_events", warehouse_scope=False, label="Sales audit events", category="sales", description="Audit events for sales domains"),
    "sales.audit.for_order": ReportDefinition(key="sales.audit.for_order", permission="sales.report.view", provider="apps.reporting.services.data.sales:get_sales_audit_for_order", warehouse_scope=False, label="Sales audit for order", category="sales", description="Audit events linked to a specific order"),
    "sales.audit.for_customer": ReportDefinition(key="sales.audit.for_customer", permission="sales.report.view", provider="apps.reporting.services.data.sales:get_sales_audit_for_customer", warehouse_scope=False, label="Sales audit for customer", category="sales", description="Audit events linked to a specific customer"),
    "sales.audit.summary": ReportDefinition(key="sales.audit.summary", permission="sales.report.view", provider="apps.reporting.services.data.sales:get_sales_audit_summary", warehouse_scope=False, label="Sales audit summary", category="sales", description="Aggregated sales audit counts"),
    "sales.audit.activity_feed": ReportDefinition(key="sales.audit.activity_feed", permission="sales.report.view", provider="apps.reporting.services.data.sales:get_sales_activity_feed", warehouse_scope=False, label="Sales activity feed", category="sales", description="Recent sales activity entries"),
}

def register_sales_report_definitions() -> None:
    for definition in SALES_REPORT_REGISTRY.values():
        ReportRegistry.register(definition)