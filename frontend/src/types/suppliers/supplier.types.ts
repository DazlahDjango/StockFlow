// frontend/src/types/suppliers/supplier.types.ts

export type SupplierStatus = "draft" | "active" | "inactive" | "blocked" | "archived";

export type SupplierType = "manufacturer" | "distributor" | "wholesaler" | "retailer" | "service_provider" | "contractor" | "individual" | "other";

export type SupplierRiskLevel = "low" | "medium" | "high" | "critical";

export type SupplierPaymentTerm = "prepaid" | "due_on_receipt" | "net_7" | "net_15" | "net_30" | "net_45" | "net_60" | "net_90" | "custom";

export interface Supplier {
    id: number;
    tenant_id: string;
    code: string;
    name: string;
    legal_name: string;
    slug: string;
    status: SupplierStatus;
    type: SupplierType;
    risk_level: SupplierRiskLevel;
    payment_term: SupplierPaymentTerm;
    email: string;
    phone: string;
    website: string;
    tax_id: string;
    vat_number: string;
    registration_number: string;
    currency: string;
    country: string;
    language: string;
    timezone: string;
    description: string;
    notes: string;
    tags: string[];
    capabilities: string[];
    custom_fields: Record<string, string>;
    credit_limit: string | null;
    lead_time_days: number | null;
    is_preferred: boolean;
    is_blocked_for_procurement: boolean;
    blocked_reason: string;
    activated_at: string | null;
    blocked_at: string | null;
    archived_at: string | null;
    external_id: string;
    metadata: Record<string, unknown>;
    primary_contact_id: number | null;
    primary_bank_account_id: number | null;
    category_ids: number[];
    created_by_id: string | null;
    updated_by_id: string | null;
    created_at: string;
    updated_at: string;
    is_deleted: boolean;
    deleted_at: string | null;
    deleted_by_id: string | null;
}

export interface SupplierListItem {
    id: number;
    tenant_id: string;
    code: string;
    name: string;
    legal_name: string;
    slug: string;
    status: SupplierStatus;
    type: SupplierType;
    risk_level: SupplierRiskLevel;
    is_preferred: boolean;
    is_blocked_for_procurement: boolean;
    currency: string;
    country: string;
    email: string;
    phone: string;
    created_at: string;
    updated_at: string;
}

export interface SupplierCreatePayload {
    name: string;
    legal_name?: string;
    slug?: string;
    code?: string;
    type?: SupplierType;
    status?: SupplierStatus;
    risk_level?: SupplierRiskLevel;
    payment_term?: SupplierPaymentTerm;
    email?: string;
    phone?: string;
    website?: string;
    tax_id?: string;
    vat_number?: string;
    registration_number?: string;
    currency?: string;
    country?: string;
    language?: string;
    timezone?: string;
    description?: string;
    notes?: string;
    tags?: string[];
    capabilities?: string[];
    custom_fields?: Record<string, string>;
    credit_limit?: string | null;
    lead_time_days?: number | null;
    is_preferred?: boolean;
    category_ids?: number[];
}

export interface SupplierUpdatePayload extends Partial<SupplierCreatePayload> { }

export interface SupplierBulkUpdateEntry extends Partial<SupplierUpdatePayload> {
    id: number;
}

export interface SupplierStatusUpdatePayload {
    status: SupplierStatus;
    reason?: string;
}

export interface SupplierBlockPayload {
    reason?: string;
}

export interface SupplierTagPayload {
    tag: string;
}

export interface SupplierCapabilityPayload {
    capability: string;
}

export interface SupplierMetadataPayload {
    custom_fields: Record<string, string>;
}

export interface SupplierCategoryLinkPayload {
    category_ids: number[];
}

export interface SupplierSummary {
    id: number;
    code: string;
    name: string;
    legal_name: string;
    status: SupplierStatus;
    type: SupplierType;
    risk_level: SupplierRiskLevel;
    is_preferred: boolean;
    is_blocked_for_procurement: boolean;
    currency: string;
    country: string;
    tags: string[];
    capabilities: string[];
    contact_count: number;
    address_count: number;
    document_count: number;
    bank_account_count: number;
    note_count: number;
    created_at: string;
    updated_at: string;
}

export interface SupplierFilters {
    status?: SupplierStatus[];
    type?: SupplierType[];
    risk_level?: SupplierRiskLevel[];
    payment_term?: SupplierPaymentTerm[];
    currency?: string;
    country?: string;
    category_id?: number[];
    tag?: string[];
    capability?: string[];
    is_preferred?: boolean;
    is_blocked_for_procurement?: boolean;
    is_deleted?: boolean;
    search?: string;
    sort_field?: string;
    sort_direction?: "asc" | "desc";
    page?: number;
    page_size?: number;
}