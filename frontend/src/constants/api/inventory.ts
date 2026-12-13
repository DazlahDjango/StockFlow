const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api";

export const inventoryTenantBase = (tenantSlug: string): string => `${API_BASE}/t/${tenantSlug}/inventory/`;

export const reasonBase = (tenantSlug: string, id: number | string): string => `${inventoryTenantBase(tenantSlug)}reasons/${id}/`;
export const movementBase = (tenantSlug: string, id: number | string): string => `${inventoryTenantBase(tenantSlug)}movements/${id}/`;
export const balanceBase = (tenantSlug: string, id: number | string): string => `${inventoryTenantBase(tenantSlug)}balances/${id}/`;
export const reservationBase = (tenantSlug: string, id: number | string): string => `${inventoryTenantBase(tenantSlug)}reservations/${id}/`;
export const transferBase = (tenantSlug: string, id: number | string): string => `${inventoryTenantBase(tenantSlug)}transfers/${id}/`;
export const adjustmentBase = (tenantSlug: string, id: number | string): string => `${inventoryTenantBase(tenantSlug)}adjustments/${id}/`;
export const countBase = (tenantSlug: string, id: number | string): string => `${inventoryTenantBase(tenantSlug)}counts/${id}/`;
export const referenceBase = (tenantSlug: string, id: number | string): string => `${inventoryTenantBase(tenantSlug)}references/${id}/`;

export const INVENTORY_API = {
    reason: {
        list: (slug: string) => `${inventoryTenantBase(slug)}reasons/`,
        detail: (slug: string, id: number | string) => reasonBase(slug, id),
        activate: (slug: string, id: number | string) => `${reasonBase(slug, id)}activate/`,
        deactivate: (slug: string, id: number | string) => `${reasonBase(slug, id)}deactivate/`,
    },
    movement: {
        list: (slug: string) => `${inventoryTenantBase(slug)}movements/`,
        detail: (slug: string, id: number | string) => movementBase(slug, id),
        history: (slug: string) => `${inventoryTenantBase(slug)}history/`,
        explanation: (slug: string) => `${inventoryTenantBase(slug)}explanation/`,
        lookup: (slug: string) => `${inventoryTenantBase(slug)}lookup/`,
    },
    balance: {
        list: (slug: string) => `${inventoryTenantBase(slug)}balances/`,
        detail: (slug: string, id: number | string) => balanceBase(slug, id),
        availability: (slug: string) => `${inventoryTenantBase(slug)}balances/availability/`,
    },
    reservation: {
        list: (slug: string) => `${inventoryTenantBase(slug)}reservations/`,
        detail: (slug: string, id: number | string) => reservationBase(slug, id),
        release: (slug: string, id: number | string) => `${reservationBase(slug, id)}release/`,
        expire: (slug: string, id: number | string) => `${reservationBase(slug, id)}expire/`,
    },
    transfer: {
        list: (slug: string) => `${inventoryTenantBase(slug)}transfers/`,
        detail: (slug: string, id: number | string) => transferBase(slug, id),
        approve: (slug: string, id: number | string) => `${transferBase(slug, id)}approve/`,
        complete: (slug: string, id: number | string) => `${transferBase(slug, id)}complete/`,
        cancel: (slug: string, id: number | string) => `${transferBase(slug, id)}cancel/`,
    },
    adjustment: {
        list: (slug: string) => `${inventoryTenantBase(slug)}adjustments/`,
        detail: (slug: string, id: number | string) => adjustmentBase(slug, id),
        approve: (slug: string, id: number | string) => `${adjustmentBase(slug, id)}approve/`,
        reject: (slug: string, id: number | string) => `${adjustmentBase(slug, id)}reject/`,
        post: (slug: string, id: number | string) => `${adjustmentBase(slug, id)}post/`,
    },
    count: {
        list: (slug: string) => `${inventoryTenantBase(slug)}counts/`,
        detail: (slug: string, id: number | string) => countBase(slug, id),
        submit: (slug: string, id: number | string) => `${countBase(slug, id)}submit/`,
        review: (slug: string, id: number | string) => `${countBase(slug, id)}review/`,
        post: (slug: string, id: number | string) => `${countBase(slug, id)}post/`,
        cancel: (slug: string, id: number | string) => `${countBase(slug, id)}cancel/`,
        variance: (slug: string, id: number | string) => `${countBase(slug, id)}variance/`,
    },
    reference: {
        list: (slug: string) => `${inventoryTenantBase(slug)}references/`,
        detail: (slug: string, id: number | string) => referenceBase(slug, id),
    },
    reconciliation: {
        run: (slug: string) => `${inventoryTenantBase(slug)}reconciliation/`,
    },
} as const;

export const INVENTORY_QUERY_KEYS = {
    reasons: (slug: string, filters?: Record<string, unknown>) => ["inventory", slug, "reasons", filters ?? {}] as const,
    reason: (slug: string, id: number | string) => ["inventory", slug, "reasons", id] as const,
    movements: (slug: string, filters?: Record<string, unknown>) => ["inventory", slug, "movements", filters ?? {}] as const,
    movement: (slug: string, id: number | string) => ["inventory", slug, "movements", id] as const,
    history: (slug: string, filters?: Record<string, unknown>) => ["inventory", slug, "history", filters ?? {}] as const,
    explanation: (slug: string, filters?: Record<string, unknown>) => ["inventory", slug, "explanation", filters ?? {}] as const,
    lookup: (slug: string, filters?: Record<string, unknown>) => ["inventory", slug, "lookup", filters ?? {}] as const,
    balances: (slug: string, filters?: Record<string, unknown>) => ["inventory", slug, "balances", filters ?? {}] as const,
    balance: (slug: string, id: number | string) => ["inventory", slug, "balances", id] as const,
    availability: (slug: string, filters?: Record<string, unknown>) => ["inventory", slug, "availability", filters ?? {}] as const,
    reservations: (slug: string, filters?: Record<string, unknown>) => ["inventory", slug, "reservations", filters ?? {}] as const,
    reservation: (slug: string, id: number | string) => ["inventory", slug, "reservations", id] as const,
    transfers: (slug: string, filters?: Record<string, unknown>) => ["inventory", slug, "transfers", filters ?? {}] as const,
    transfer: (slug: string, id: number | string) => ["inventory", slug, "transfers", id] as const,
    adjustments: (slug: string, filters?: Record<string, unknown>) => ["inventory", slug, "adjustments", filters ?? {}] as const,
    adjustment: (slug: string, id: number | string) => ["inventory", slug, "adjustments", id] as const,
    counts: (slug: string, filters?: Record<string, unknown>) => ["inventory", slug, "counts", filters ?? {}] as const,
    count: (slug: string, id: number | string) => ["inventory", slug, "counts", id] as const,
    variance: (slug: string, id: number | string) => ["inventory", slug, "counts", id, "variance"] as const,
    references: (slug: string, filters?: Record<string, unknown>) => ["inventory", slug, "references", filters ?? {}] as const,
    reference: (slug: string, id: number | string) => ["inventory", slug, "references", id] as const,
    reconciliation: (slug: string) => ["inventory", slug, "reconciliation"] as const,
} as const;