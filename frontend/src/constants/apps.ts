export const APP_CONFIG = {
    name: import.meta.env.VITE_APP_NAME || "StockFlow",
    defaultLocale: "en",
    defaultPageSize: 25,
    maxPageSize: 100,
} as const;

export const STORAGE_KEYS = {
    sidebarCollapsed: "stockflow:sidebar-collapsed",
    tableDensity: "stockflow:table-density",
} as const;