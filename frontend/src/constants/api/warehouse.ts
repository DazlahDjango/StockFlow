const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api";

export const warehouseTenantBase = (tenantSlug: string): string => `${API_BASE}/t/${tenantSlug}/warehouse/`;

export const warehouseBase = (tenantSlug: string, warehouseId: number | string): string => `${warehouseTenantBase(tenantSlug)}warehouses/${warehouseId}/`;

export const WAREHOUSE_API = {
    warehouse: {
        list: (slug: string) => `${warehouseTenantBase(slug)}warehouses/`,
        detail: (slug: string, id: number | string) => `${warehouseBase(slug, id)}`,
        activate: (slug: string, id: number | string) => `${warehouseBase(slug, id)}activate/`,
        deactivate: (slug: string, id: number | string) => `${warehouseBase(slug, id)}deactivate/`,
        suspend: (slug: string, id: number | string) => `${warehouseBase(slug, id)}suspend/`,
        resume: (slug: string, id: number | string) => `${warehouseBase(slug, id)}resume/`,
        archive: (slug: string, id: number | string) => `${warehouseBase(slug, id)}archive/`,
        restore: (slug: string, id: number | string) => `${warehouseBase(slug, id)}restore/`,
        setDefault: (slug: string, id: number | string) => `${warehouseBase(slug, id)}set-default/`,
        unsetDefault: (slug: string, id: number | string) => `${warehouseBase(slug, id)}unset-default/`,
    },
    location: {
        list: (slug: string, wId: number | string) => `${warehouseBase(slug, wId)}locations/`,
        detail: (slug: string, wId: number | string, id: number | string) => `${warehouseBase(slug, wId)}locations/${id}/`,
        move: (slug: string, wId: number | string, id: number | string) => `${warehouseBase(slug, wId)}locations/${id}/move/`,
        archive: (slug: string, wId: number | string, id: number | string) => `${warehouseBase(slug, wId)}locations/${id}/archive/`,
        restore: (slug: string, wId: number | string, id: number | string) => `${warehouseBase(slug, wId)}locations/${id}/restore/`,
        setDefault: (slug: string, wId: number | string, id: number | string) => `${warehouseBase(slug, wId)}locations/${id}/set-default/`,
        defaults: (slug: string, wId: number | string) => `${warehouseBase(slug, wId)}locations/defaults/`,
        tree: (slug: string, wId: number | string) => `${warehouseBase(slug, wId)}locations/tree/`,
    },
    assignment: {
        list: (slug: string, wId: number | string) => `${warehouseBase(slug, wId)}assignments/`,
        detail: (slug: string, wId: number | string, id: number | string) => `${warehouseBase(slug, wId)}assignments/${id}/`,
        bulkAssign: (slug: string, wId: number | string) => `${warehouseBase(slug, wId)}assignments/bulk-assign/`,
        updateRole: (slug: string, wId: number | string, id: number | string) => `${warehouseBase(slug, wId)}assignments/${id}/update-role/`,
        setPrimary: (slug: string, wId: number | string, id: number | string) => `${warehouseBase(slug, wId)}assignments/${id}/set-primary/`,
        suspend: (slug: string, wId: number | string, id: number | string) => `${warehouseBase(slug, wId)}assignments/${id}/suspend/`,
        resume: (slug: string, wId: number | string, id: number | string) => `${warehouseBase(slug, wId)}assignments/${id}/resume/`,
        revoke: (slug: string, wId: number | string, id: number | string) => `${warehouseBase(slug, wId)}assignments/${id}/revoke/`,
    },
    capacity: {
        list: (slug: string, wId: number | string) => `${warehouseBase(slug, wId)}capacities/`,
        detail: (slug: string, wId: number | string, id: number | string) => `${warehouseBase(slug, wId)}capacities/${id}/`,
        updateLimit: (slug: string, wId: number | string, id: number | string) => `${warehouseBase(slug, wId)}capacities/${id}/update-limit/`,
        enable: (slug: string, wId: number | string, id: number | string) => `${warehouseBase(slug, wId)}capacities/${id}/enable/`,
        disable: (slug: string, wId: number | string, id: number | string) => `${warehouseBase(slug, wId)}capacities/${id}/disable/`,
        reserve: (slug: string, wId: number | string, id: number | string) => `${warehouseBase(slug, wId)}capacities/${id}/reserve/`,
        release: (slug: string, wId: number | string, id: number | string) => `${warehouseBase(slug, wId)}capacities/${id}/release/`,
        utilization: (slug: string, wId: number | string) => `${warehouseBase(slug, wId)}capacities/utilization/`,
    },
    settings: {
        detail: (slug: string, wId: number | string) => `${warehouseBase(slug, wId)}settings/`,
        reset: (slug: string, wId: number | string) => `${warehouseBase(slug, wId)}settings/reset/`,
    }
} as const;

export const WAREHOUSE_QUERY_KEYS = {
    warehouses: (slug: string) => ["warehouse", slug, "list"] as const,
    warehouse: (slug: string, id: number | string) => ["warehouse", slug, "detail", id] as const,
    locations: (slug: string, wId: number | string) => ["warehouse", slug, wId, "locations"] as const,
    location: (slug: string, wId: number | string, id: number | string) => ["warehouse", slug, wId, "locations", id] as const,
    locationTree: (slug: string, wId: number | string) => ["warehouse", slug, wId, "locations", "tree"] as const,
    locationDefaults: (slug: string, wId: number | string) => ["warehouse", slug, wId, "locations", "defaults"] as const,
    assignments: (slug: string, wId: number | string) => ["warehouse", slug, wId, "assignments"] as const,
    assignment: (slug: string, wId: number | string, id: number | string) => ["warehouse", slug, wId, "assignments", id] as const,
    capacities: (slug: string, wId: number | string) => ["warehouse", slug, wId, "capacities"] as const,
    capacity: (slug: string, wId: number | string, id: number | string) => ["warehouse", slug, wId, "capacities", id] as const,
    capacityUtilization: (slug: string, wId: number | string) => ["warehouse", slug, wId, "capacities", "utilization"] as const,
    settings: (slug: string, wId: number | string) => ["warehouse", slug, wId, "settings"] as const,
} as const;