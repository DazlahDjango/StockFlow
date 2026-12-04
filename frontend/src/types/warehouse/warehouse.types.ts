export type WarehouseStatus = "draft" | "active" | "inactive" | "suspended" | "archived";
export type WarehouseType = "standard" | "distribution" | "store" | "cold" | "hazmat" | "cross_dock" | "bonded" | "virtual";
export type WarehouseVisibility = "tenant" | "assigned" | "restricted";
export type WarehouseCodeStrategy = "auto_sequential" | "auto_slug" | "manual";

export interface Warehouse {
    id: number;
    tenant_id: string;
    code: string;
    slug: string;
    name: string;
    description: string;
    warehouse_type: WarehouseType;
    status: WarehouseStatus;
    visibility: WarehouseVisibility;
    code_strategy: WarehouseCodeStrategy;
    is_default: boolean;
    address_line_1: string;
    address_line_2: string;
    city: string;
    state: string;
    postal_code: string;
    country: string;
    latitude: string | null;
    longitude: string | null;
    phone: string;
    email: string;
    contact_name: string;
    timezone: string;
    currency: string;
    metadata: Record<string, unknown>;
    location_count?: number;
    assignment_count?: number;
    activated_at: string | null;
    suspended_at: string | null;
    archived_at: string | null;
    created_at: string;
    updated_at: string;
    created_by: number | null;
    updated_by: number | null;
}

export interface WarehouseCreatePayload {
    name: string;
    code?: string;
    slug?: string;
    warehouse_type?: WarehouseType;
    description?: string;
    address_line_1?: string;
    address_line_2?: string;
    city?: string;
    state?: string;
    postal_code?: string;
    country?: string;
    phone?: string;
    email?: string;
    contact_name?: string;
    timezone?: string;
    currency?: string;
    metadata?: Record<string, unknown>;
}

export interface WarehouseUpdatePayload {
    name?: string;
    code?: string;
    slug?: string;
    warehouse_type?: WarehouseType;
    visibility?: WarehouseVisibility;
    description?: string;
    address_line_1?: string;
    address_line_2?: string;
    city?: string;
    state?: string;
    postal_code?: string;
    country?: string;
    latitude?: number | null;
    longitude?: number | null;
    phone?: string;
    email?: string;
    contact_name?: string;
    timezone?: string;
    currency?: string;
    metadata?: Record<string, unknown>;
}