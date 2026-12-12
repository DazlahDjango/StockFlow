// frontend/src/types/suppliers/address.types.ts

export type SupplierAddressType = "billing" | "shipping" | "registered" | "warehouse" | "returns" | "other";

export interface SupplierAddress {
    id: number;
    tenant_id: string;
    supplier_id: number;
    address_type: SupplierAddressType;
    label: string;
    line1: string;
    line2: string;
    city: string;
    state: string;
    postal_code: string;
    country: string;
    phone: string;
    is_default: boolean;
    formatted: string;
    metadata: Record<string, unknown>;
    created_by_id: string | null;
    updated_by_id: string | null;
    created_at: string;
    updated_at: string;
    is_deleted: boolean;
    deleted_at: string | null;
    deleted_by_id: string | null;
}

export interface SupplierAddressListItem {
    id: number;
    tenant_id: string;
    supplier_id: number;
    address_type: SupplierAddressType;
    label: string;
    line1: string;
    line2: string;
    city: string;
    state: string;
    postal_code: string;
    country: string;
    is_default: boolean;
    created_at: string;
    updated_at: string;
}

export interface SupplierAddressCreatePayload {
    address_type?: SupplierAddressType;
    label?: string;
    line1: string;
    line2?: string;
    city: string;
    state?: string;
    postal_code?: string;
    country: string;
    phone?: string;
    is_default?: boolean;
    metadata?: Record<string, unknown>;
}

export interface SupplierAddressUpdatePayload extends Partial<SupplierAddressCreatePayload> { }