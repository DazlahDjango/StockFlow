export const WAREHOUSE_ROUTES = {
    root: "warehouse",
    warehouses: "warehouses",
    warehouseDetail: "warehouses/:warehouseId",
    dashboard: "dashboard",
    locations: "locations",
    assignments: "assignments",
    capacities: "capacities",
    settings: "settings",
} as const;

export const warehousePaths = {
    root: (slug: string) => `/t/${slug}/warehouse`,
    warehouses: (slug: string) => `/t/${slug}/warehouse/warehouses`,
    warehouseDetail: (slug: string, id: string | number) => `/t/${slug}/warehouse/warehouses/${id}`,
    dashboard: (slug: string, id: string | number) => `/t/${slug}/warehouse/warehouses/${id}/dashboard`,
    locations: (slug: string, id: string | number) => `/t/${slug}/warehouse/warehouses/${id}/locations`,
    assignments: (slug: string, id: string | number) => `/t/${slug}/warehouse/warehouses/${id}/assignments`,
    capacities: (slug: string, id: string | number) => `/t/${slug}/warehouse/warehouses/${id}/capacities`,
    settings: (slug: string, id: string | number) => `/t/${slug}/warehouse/warehouses/${id}/settings`,
} as const;