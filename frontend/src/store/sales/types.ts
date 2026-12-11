// frontend/src/store/sales/types.ts

import type { SalesActor, SalesPolicySnapshot } from "@/types/sales";

export interface SalesListMeta {
    page: number;
    pageSize: number;
    totalCount: number;
    totalPages: number;
}

export interface SalesAsyncState {
    loading: boolean;
    error: string | null;
    lastUpdated: number | null;
}

export interface SalesEntityState<T, L = T> extends SalesAsyncState {
    items: L[];
    byId: Record<string, T>;
    meta: SalesListMeta;
    filters: Record<string, unknown>;
}

export interface SalesDetailState<T> extends SalesAsyncState {
    data: T | null;
}

export interface SalesActorState extends SalesAsyncState {
    actor: SalesActor | null;
    policies: SalesPolicySnapshot | null;
    permissions: string[];
    warehouseIds: string[];
    isAdmin: boolean;
}

export interface SalesState {
    actor: SalesActorState;

    customers: SalesEntityState<import("@/types/sales").Customer, import("@/types/sales").CustomerListItem>;
    customerDetail: SalesDetailState<import("@/types/sales").Customer>;

    customerContacts: SalesEntityState<import("@/types/sales").CustomerContact, import("@/types/sales").CustomerContactListItem>;
    customerContactDetail: SalesDetailState<import("@/types/sales").CustomerContact>;

    orders: SalesEntityState<import("@/types/sales").SalesOrder, import("@/types/sales").SalesOrderListItem>;
    orderDetail: SalesDetailState<import("@/types/sales").SalesOrder>;

    orderLines: SalesEntityState<import("@/types/sales").SalesOrderLine, import("@/types/sales").SalesOrderLineListItem>;

    orderApprovals: SalesAsyncState & { items: import("@/types/sales").SalesOrder[] };

    cancellations: SalesEntityState<import("@/types/sales").Cancellation, import("@/types/sales").CancellationListItem>;
    cancellationDetail: SalesDetailState<import("@/types/sales").Cancellation>;

    availabilitySnapshot: SalesDetailState<import("@/types/sales").AvailabilitySnapshot>;
    warehouseAvailability: SalesDetailState<import("@/types/sales").WarehouseAvailability>;
    availabilityBulk: SalesDetailState<import("@/types/sales").AvailabilityBulkResponse>;
    availabilityCheck: SalesDetailState<import("@/types/sales").AvailabilityCheckResponse>;
    inventorySnapshot: SalesDetailState<import("@/types/sales").InventorySnapshot>;

    reservations: SalesEntityState<import("@/types/sales").Reservation, import("@/types/sales").ReservationListItem>;
    reservationDetail: SalesDetailState<import("@/types/sales").Reservation>;
    reservationsExpiring: SalesAsyncState & { items: import("@/types/sales").ReservationListItem[] };

    fulfilments: SalesEntityState<import("@/types/sales").Fulfilment, import("@/types/sales").FulfilmentListItem>;
    fulfilmentDetail: SalesDetailState<import("@/types/sales").Fulfilment>;

    dispatches: SalesEntityState<import("@/types/sales").Dispatch, import("@/types/sales").DispatchListItem>;
    dispatchDetail: SalesDetailState<import("@/types/sales").Dispatch>;

    returns: SalesEntityState<import("@/types/sales").ReturnOrder, import("@/types/sales").ReturnOrderListItem>;
    returnDetail: SalesDetailState<import("@/types/sales").ReturnOrder>;
    returnReasons: SalesDetailState<import("@/types/sales").ReturnReasonListResponse>;

    policies: SalesEntityState<import("@/types/sales").SalesPolicy, import("@/types/sales").SalesPolicyListItem>;
    policyDetail: SalesDetailState<import("@/types/sales").SalesPolicy>;
    policySnapshot: SalesDetailState<import("@/types/sales").SalesPolicySnapshot>;

    notes: SalesEntityState<import("@/types/sales").SalesNote, import("@/types/sales").SalesNoteListItem>;
    noteDetail: SalesDetailState<import("@/types/sales").SalesNote>;
}