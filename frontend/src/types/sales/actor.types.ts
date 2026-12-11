// frontend/src/types/sales/actor.types.ts

export interface SalesActor {
    user_id: string;
    tenant_id: string;
    membership_id: string;
    email: string;
    user_type: string;
    role_codes: string[];
    permission_codes: string[];
    is_tenant_owner: boolean;
    is_tenant_admin: boolean;
    is_platform_admin: boolean;
    is_superuser: boolean;
    warehouse_ids: string[];
    can_override_price: boolean;
    can_override_discount: boolean;
    max_discount_percent: number;
    can_approve_orders: boolean;
    can_cancel_orders: boolean;
    can_approve_returns: boolean;
    can_write_off_returns: boolean;
    can_view_reports: boolean;
    can_export: boolean;
    sales_policy_snapshot: Record<string, unknown>;
}

export type SalesPermissionCode =
    | "sales.order.view"
    | "sales.order.create"
    | "sales.order.edit"
    | "sales.order.delete"
    | "sales.order.submit"
    | "sales.order.approve"
    | "sales.order.reject"
    | "sales.order.confirm"
    | "sales.order.cancel"
    | "sales.order.hold"
    | "sales.order.release"
    | "sales.order.export"
    | "sales.order.price_override"
    | "sales.order.discount_override"
    | "sales.reservation.view"
    | "sales.reservation.create"
    | "sales.reservation.release"
    | "sales.fulfilment.view"
    | "sales.fulfilment.pick"
    | "sales.fulfilment.pack"
    | "sales.dispatch.view"
    | "sales.dispatch.create"
    | "sales.dispatch.confirm"
    | "sales.dispatch.cancel"
    | "sales.return.view"
    | "sales.return.request"
    | "sales.return.approve"
    | "sales.return.reject"
    | "sales.return.receive"
    | "sales.return.restock"
    | "sales.return.write_off"
    | "sales.customer.view"
    | "sales.customer.create"
    | "sales.customer.edit"
    | "sales.customer.delete"
    | "sales.customer.blacklist"
    | "sales.customer.export"
    | "sales.policy.view"
    | "sales.policy.edit"
    | "sales.note.view"
    | "sales.note.create"
    | "sales.note.edit"
    | "sales.note.delete"
    | "sales.report.view"
    | "sales.report.export";

export interface SalesScope {
    tenantId: string;
    actor: SalesActor | null;
    permissionCodes: SalesPermissionCode[];
    warehouseIds: string[];
    isAdmin: boolean;
    can: (code: SalesPermissionCode) => boolean;
    hasWarehouseScope: boolean;
    canAccessWarehouse: (warehouseId: string) => boolean;
}