// frontend/src/types/sales/policy.types.ts

export type SalesConfigKey =
    | "reservation_policy"
    | "reservation_ttl_hours"
    | "approval_threshold"
    | "approval_required"
    | "auto_confirm"
    | "auto_reserve"
    | "allow_backorder"
    | "allow_partial_fulfilment"
    | "allow_partial_dispatch"
    | "return_window_days"
    | "return_requires_approval"
    | "default_payment_terms"
    | "default_shipping_method"
    | "default_tax_mode"
    | "default_discount_type"
    | "max_order_lines"
    | "max_order_quantity"
    | "require_customer"
    | "require_warehouse"
    | "require_shipping_address"
    | "allow_manual_discount"
    | "max_manual_discount_percent"
    | "low_stock_warn"
    | "order_number_prefix"
    | "order_number_format"
    | "return_number_prefix"
    | "dispatch_number_prefix"
    | "customer_number_prefix"
    | "allow_negative_stock"
    | "price_override_allowed"
    | "price_override_roles"
    | "notification_channels";

export type SalesPolicyValue = Record<string, unknown>;

export interface SalesPolicy {
    id: string;
    tenant_id: string;
    key: SalesConfigKey;
    value: SalesPolicyValue;
    group: string;
    description: string;
    is_enabled: boolean;
    is_required: boolean;
    is_overridable: boolean;
    overridden_by_id: string | null;
    overridden_at: string | null;
    created_at: string;
    updated_at: string;
    created_by_id: string | null;
    updated_by_id: string | null;
}

export interface SalesPolicyListItem {
    id: string;
    key: SalesConfigKey;
    group: string;
    is_enabled: boolean;
    is_required: boolean;
    is_overridable: boolean;
    overridden_at: string | null;
    updated_at: string;
}

export interface SalesPolicyUpdatePayload {
    key: SalesConfigKey;
    value: SalesPolicyValue;
    is_enabled?: boolean;
    is_required?: boolean;
    is_overridable?: boolean;
    description?: string;
}

export interface SalesPolicySnapshot {
    [key: string]: SalesPolicyValue;
}

export interface SalesPolicyFilters {
    key?: SalesConfigKey[];
    group?: string;
    is_enabled?: boolean;
    is_required?: boolean;
    is_overridable?: boolean;
    search?: string;
}