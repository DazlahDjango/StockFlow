// src/types/tenants/tenant.types.ts

/**
 * Lifecycle states of a tenant workspace.
 * ASSUMPTION: values derived from the architecture doc + activate/suspend/archive
 * endpoints. Confirm against apps/tenants/models.py::Tenant.Status.
 */
export type TenantStatus = "active" | "suspended" | "archived" | "pending";

/** GET /t/{slug}/  and  GET /tenants/  item shape (TenantReadSerializer). */
export interface Tenant {
    id: number;
    slug: string;
    name: string;
    legal_name: string | null;
    contact_email: string | null;
    contact_phone: string | null;
    country: string | null;   // ISO country code, uppercased by serializer
    currency: string | null;  // ISO currency code, uppercased by serializer
    timezone: string | null;  // IANA tz
    status: TenantStatus;
    owner: number;            // user id
    owner_email: string;      // ⚠️ exposed to all members on backend; UI-gate until filtered
    member_count?: number;    // optional; not always annotated
    created_at: string;       // ISO 8601
}

/** GET /t/{slug}/settings/ (SettingsReadSerializer). */
export interface TenantSettings {
    allow_negative_stock: boolean;
    require_po_approval: boolean;
    require_stock_adjustment_reason: boolean;
    default_warehouse_code: string | null;
    po_approval_threshold: string | null; // Decimal serialized as string
    timezone: string | null;
    currency: string | null;
    locale: string | null;
    created_at: string;
    updated_at: string;
}

export type TenantDomainStatus = "pending" | "verified" | "failed";

/** GET /t/{slug}/domains/ item (DomainReadSerializer). */
export interface TenantDomain {
    id: number;
    hostname: string;
    status: TenantDomainStatus;
    is_primary: boolean;
    verified_at: string | null;
    failed_at: string | null;
    created_at: string;
    /**
     * ⚠️ Returned ONLY on the POST create response (DomainListCreateView.post).
     * Never present on list/detail reads. Do not persist or log this value.
     */
    verification_token?: string;
}