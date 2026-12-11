// frontend/src/constants/api/sales.ts

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api";

export const salesTenantBase = (tenantSlug: string): string => `${API_BASE}/t/${tenantSlug}/sales/`;

export const SALES_API = {
    customers: (slug: string) => `${salesTenantBase(slug)}customers/`,
    customerDetail: (slug: string, pk: string) => `${salesTenantBase(slug)}customers/${pk}/`,
    customerBlacklist: (slug: string, pk: string) => `${salesTenantBase(slug)}customers/${pk}/blacklist/`,
    customerUnblacklist: (slug: string, pk: string) => `${salesTenantBase(slug)}customers/${pk}/unblacklist/`,
    customerStatus: (slug: string, pk: string) => `${salesTenantBase(slug)}customers/${pk}/status/`,
    customerExport: (slug: string) => `${salesTenantBase(slug)}customers/export/`,

    customerContacts: (slug: string) => `${salesTenantBase(slug)}customer-contacts/`,
    customerContactDetail: (slug: string, pk: string) => `${salesTenantBase(slug)}customer-contacts/${pk}/`,
    customerContactPrimary: (slug: string, pk: string) => `${salesTenantBase(slug)}customer-contacts/${pk}/primary/`,
    customerContactDeactivate: (slug: string, pk: string) => `${salesTenantBase(slug)}customer-contacts/${pk}/deactivate/`,

    orders: (slug: string) => `${salesTenantBase(slug)}orders/`,
    orderDetail: (slug: string, pk: string) => `${salesTenantBase(slug)}orders/${pk}/`,
    orderConfirm: (slug: string, pk: string) => `${salesTenantBase(slug)}orders/${pk}/confirm/`,
    orderHold: (slug: string, pk: string) => `${salesTenantBase(slug)}orders/${pk}/hold/`,
    orderRelease: (slug: string, pk: string) => `${salesTenantBase(slug)}orders/${pk}/release/`,
    orderCancel: (slug: string, pk: string) => `${salesTenantBase(slug)}orders/${pk}/cancel/`,
    orderPendingAvailability: (slug: string, pk: string) => `${salesTenantBase(slug)}orders/${pk}/pending-availability/`,
    orderAllowedTransitions: (slug: string, pk: string) => `${salesTenantBase(slug)}orders/${pk}/allowed-transitions/`,
    orderExport: (slug: string) => `${salesTenantBase(slug)}orders/export/`,

    orderLines: (slug: string) => `${salesTenantBase(slug)}order-lines/`,
    orderLineDetail: (slug: string, pk: string) => `${salesTenantBase(slug)}order-lines/${pk}/`,
    orderLinesReorder: (slug: string) => `${salesTenantBase(slug)}order-lines/reorder/`,

    orderConfirmationConfirm: (slug: string, pk: string) => `${salesTenantBase(slug)}order-confirmation/${pk}/confirm/`,
    orderConfirmationReadiness: (slug: string, pk: string) => `${salesTenantBase(slug)}order-confirmation/${pk}/readiness/`,
    orderConfirmationAutoConfirm: (slug: string, pk: string) => `${salesTenantBase(slug)}order-confirmation/${pk}/auto-confirm/`,

    orderApprovalPending: (slug: string) => `${salesTenantBase(slug)}order-approval/pending/`,
    orderApprovalSubmit: (slug: string, pk: string) => `${salesTenantBase(slug)}order-approval/${pk}/submit/`,
    orderApprovalApprove: (slug: string, pk: string) => `${salesTenantBase(slug)}order-approval/${pk}/approve/`,
    orderApprovalReject: (slug: string, pk: string) => `${salesTenantBase(slug)}order-approval/${pk}/reject/`,
    orderApprovalEscalate: (slug: string, pk: string) => `${salesTenantBase(slug)}order-approval/${pk}/escalate/`,
    orderApprovalWithdraw: (slug: string, pk: string) => `${salesTenantBase(slug)}order-approval/${pk}/withdraw/`,

    orderCancellation: (slug: string) => `${salesTenantBase(slug)}order-cancellation/`,
    orderCancellationDetail: (slug: string, pk: string) => `${salesTenantBase(slug)}order-cancellation/${pk}/`,
    orderCancellationApprove: (slug: string, pk: string) => `${salesTenantBase(slug)}order-cancellation/${pk}/approve/`,
    orderCancellationReject: (slug: string, pk: string) => `${salesTenantBase(slug)}order-cancellation/${pk}/reject/`,
    orderCancellationOrder: (slug: string, pk: string) => `${salesTenantBase(slug)}order-cancellation/${pk}/order/`,

    availabilityProduct: (slug: string, productId: string) => `${salesTenantBase(slug)}availability/product/${productId}/`,
    availabilityWarehouse: (slug: string, warehouseId: string) => `${salesTenantBase(slug)}availability/warehouse/${warehouseId}/`,
    availabilityBulk: (slug: string) => `${salesTenantBase(slug)}availability/bulk/`,
    availabilityCheck: (slug: string) => `${salesTenantBase(slug)}availability/check/`,
    availabilityInventorySnapshot: (slug: string, productId: string) => `${salesTenantBase(slug)}availability/inventory-snapshot/${productId}/`,

    reservations: (slug: string) => `${salesTenantBase(slug)}reservations/`,
    reservationDetail: (slug: string, pk: string) => `${salesTenantBase(slug)}reservations/${pk}/`,
    reservationRelease: (slug: string, pk: string) => `${salesTenantBase(slug)}reservations/${pk}/release/`,
    reservationReserveOrder: (slug: string) => `${salesTenantBase(slug)}reservations/reserve-order/`,
    reservationExpiring: (slug: string) => `${salesTenantBase(slug)}reservations/expiring/`,

    fulfilments: (slug: string) => `${salesTenantBase(slug)}fulfilments/`,
    fulfilmentDetail: (slug: string, pk: string) => `${salesTenantBase(slug)}fulfilments/${pk}/`,
    fulfilmentPickStart: (slug: string, pk: string) => `${salesTenantBase(slug)}fulfilments/${pk}/pick/start/`,
    fulfilmentPickRecord: (slug: string, pk: string) => `${salesTenantBase(slug)}fulfilments/${pk}/pick/record/`,
    fulfilmentPickComplete: (slug: string, pk: string) => `${salesTenantBase(slug)}fulfilments/${pk}/pick/complete/`,
    fulfilmentPickCancel: (slug: string, pk: string) => `${salesTenantBase(slug)}fulfilments/${pk}/pick/cancel/`,
    fulfilmentPackStart: (slug: string, pk: string) => `${salesTenantBase(slug)}fulfilments/${pk}/pack/start/`,
    fulfilmentPackRecord: (slug: string, pk: string) => `${salesTenantBase(slug)}fulfilments/${pk}/pack/record/`,
    fulfilmentPackComplete: (slug: string, pk: string) => `${salesTenantBase(slug)}fulfilments/${pk}/pack/complete/`,
    fulfilmentPackReady: (slug: string, pk: string) => `${salesTenantBase(slug)}fulfilments/${pk}/pack/ready/`,
    fulfilmentPackFail: (slug: string, pk: string) => `${salesTenantBase(slug)}fulfilments/${pk}/pack/fail/`,
    fulfilmentCancel: (slug: string, pk: string) => `${salesTenantBase(slug)}fulfilments/${pk}/cancel/`,
    fulfilmentFail: (slug: string, pk: string) => `${salesTenantBase(slug)}fulfilments/${pk}/fail/`,
    fulfilmentReverse: (slug: string, pk: string) => `${salesTenantBase(slug)}fulfilments/${pk}/reverse/`,
    fulfilmentReopen: (slug: string, pk: string) => `${salesTenantBase(slug)}fulfilments/${pk}/reopen/`,

    dispatches: (slug: string) => `${salesTenantBase(slug)}dispatches/`,
    dispatchDetail: (slug: string, pk: string) => `${salesTenantBase(slug)}dispatches/${pk}/`,
    dispatchReady: (slug: string, pk: string) => `${salesTenantBase(slug)}dispatches/${pk}/ready/`,
    dispatchInTransit: (slug: string, pk: string) => `${salesTenantBase(slug)}dispatches/${pk}/in-transit/`,
    dispatchDelivered: (slug: string, pk: string) => `${salesTenantBase(slug)}dispatches/${pk}/delivered/`,
    dispatchFailed: (slug: string, pk: string) => `${salesTenantBase(slug)}dispatches/${pk}/failed/`,
    dispatchCancel: (slug: string, pk: string) => `${salesTenantBase(slug)}dispatches/${pk}/cancel/`,

    returns: (slug: string) => `${salesTenantBase(slug)}returns/`,
    returnDetail: (slug: string, pk: string) => `${salesTenantBase(slug)}returns/${pk}/`,
    returnUpdateLines: (slug: string, pk: string) => `${salesTenantBase(slug)}returns/${pk}/update-lines/`,
    returnSubmit: (slug: string, pk: string) => `${salesTenantBase(slug)}returns/${pk}/submit/`,
    returnApprove: (slug: string, pk: string) => `${salesTenantBase(slug)}returns/${pk}/approve/`,
    returnReject: (slug: string, pk: string) => `${salesTenantBase(slug)}returns/${pk}/reject/`,
    returnReceive: (slug: string, pk: string) => `${salesTenantBase(slug)}returns/${pk}/receive/`,
    returnLineReceived: (slug: string, pk: string) => `${salesTenantBase(slug)}returns/${pk}/line-received/`,
    returnCompleteInspection: (slug: string, pk: string) => `${salesTenantBase(slug)}returns/${pk}/complete-inspection/`,
    returnLineDisposition: (slug: string, pk: string) => `${salesTenantBase(slug)}returns/${pk}/line-disposition/`,
    returnBulkDisposition: (slug: string, pk: string) => `${salesTenantBase(slug)}returns/${pk}/bulk-disposition/`,
    returnRestock: (slug: string, pk: string) => `${salesTenantBase(slug)}returns/${pk}/restock/`,
    returnWriteOff: (slug: string, pk: string) => `${salesTenantBase(slug)}returns/${pk}/write-off/`,
    returnCancel: (slug: string, pk: string) => `${salesTenantBase(slug)}returns/${pk}/cancel/`,
    returnReverse: (slug: string, pk: string) => `${salesTenantBase(slug)}returns/${pk}/reverse/`,
    returnReasons: (slug: string) => `${salesTenantBase(slug)}return-reasons/`,

    policies: (slug: string) => `${salesTenantBase(slug)}policies/`,
    policyDetail: (slug: string, pk: string) => `${salesTenantBase(slug)}policies/${pk}/`,
    policySnapshot: (slug: string) => `${salesTenantBase(slug)}policies/snapshot/`,

    notes: (slug: string) => `${salesTenantBase(slug)}notes/`,
    noteDetail: (slug: string, pk: string) => `${salesTenantBase(slug)}notes/${pk}/`,
    notePin: (slug: string, pk: string) => `${salesTenantBase(slug)}notes/${pk}/pin/`,
    noteUnpin: (slug: string, pk: string) => `${salesTenantBase(slug)}notes/${pk}/unpin/`,
} as const;

export const SALES_QUERY_KEYS = {
    customers: (slug: string) => ["sales", slug, "customers"] as const,
    customer: (slug: string, pk: string) => ["sales", slug, "customers", pk] as const,
    customerContacts: (slug: string, customerId: string) => ["sales", slug, "customer-contacts", customerId] as const,
    customerContact: (slug: string, pk: string) => ["sales", slug, "customer-contacts", pk] as const,

    orders: (slug: string) => ["sales", slug, "orders"] as const,
    order: (slug: string, pk: string) => ["sales", slug, "orders", pk] as const,
    orderLines: (slug: string, orderId: string) => ["sales", slug, "orders", orderId, "lines"] as const,
    orderLine: (slug: string, pk: string) => ["sales", slug, "order-lines", pk] as const,
    orderPendingAvailability: (slug: string, pk: string) => ["sales", slug, "orders", pk, "pending-availability"] as const,
    orderAllowedTransitions: (slug: string, pk: string) => ["sales", slug, "orders", pk, "allowed-transitions"] as const,
    orderApprovalPending: (slug: string) => ["sales", slug, "order-approval", "pending"] as const,
    orderCancellation: (slug: string, pk: string) => ["sales", slug, "order-cancellation", pk] as const,
    orderCancellations: (slug: string, orderId: string) => ["sales", slug, "order-cancellation", "order", orderId] as const,

    availabilityProduct: (slug: string, productId: string, warehouseId?: string) => ["sales", slug, "availability", "product", productId, warehouseId ?? null] as const,
    availabilityWarehouse: (slug: string, warehouseId: string) => ["sales", slug, "availability", "warehouse", warehouseId] as const,
    availabilityInventorySnapshot: (slug: string, productId: string, warehouseId?: string) => ["sales", slug, "availability", "inventory-snapshot", productId, warehouseId ?? null] as const,

    reservations: (slug: string) => ["sales", slug, "reservations"] as const,
    reservation: (slug: string, pk: string) => ["sales", slug, "reservations", pk] as const,
    reservationsExpiring: (slug: string) => ["sales", slug, "reservations", "expiring"] as const,
    reservationsByOrder: (slug: string, orderId: string) => ["sales", slug, "reservations", "order", orderId] as const,

    fulfilments: (slug: string) => ["sales", slug, "fulfilments"] as const,
    fulfilment: (slug: string, pk: string) => ["sales", slug, "fulfilments", pk] as const,
    fulfilmentsByOrder: (slug: string, orderId: string) => ["sales", slug, "fulfilments", "order", orderId] as const,

    dispatches: (slug: string) => ["sales", slug, "dispatches"] as const,
    dispatch: (slug: string, pk: string) => ["sales", slug, "dispatches", pk] as const,
    dispatchesByOrder: (slug: string, orderId: string) => ["sales", slug, "dispatches", "order", orderId] as const,

    returns: (slug: string) => ["sales", slug, "returns"] as const,
    returnDetail: (slug: string, pk: string) => ["sales", slug, "returns", pk] as const,
    returnsByOrder: (slug: string, orderId: string) => ["sales", slug, "returns", "order", orderId] as const,
    returnReasons: (slug: string) => ["sales", slug, "return-reasons"] as const,

    policies: (slug: string) => ["sales", slug, "policies"] as const,
    policy: (slug: string, pk: string) => ["sales", slug, "policies", pk] as const,
    policySnapshot: (slug: string) => ["sales", slug, "policies", "snapshot"] as const,

    notes: (slug: string) => ["sales", slug, "notes"] as const,
    note: (slug: string, pk: string) => ["sales", slug, "notes", pk] as const,
    notesByOrder: (slug: string, orderId: string) => ["sales", slug, "notes", "order", orderId] as const,
    notesByCustomer: (slug: string, customerId: string) => ["sales", slug, "notes", "customer", customerId] as const,
} as const;

export const SALES_STORAGE_KEYS = {
    actorSnapshot: "stockflow.sales.actor_snapshot",
    policySnapshot: "stockflow.sales.policy_snapshot",
    lastOrderFilters: "stockflow.sales.last_order_filters",
    lastCustomerFilters: "stockflow.sales.last_customer_filters",
    lastReturnFilters: "stockflow.sales.last_return_filters",
    draftOrder: "stockflow.sales.draft_order",
} as const;