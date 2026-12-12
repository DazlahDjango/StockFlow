// frontend/src/contexts/suppliers/index.ts

import { createContext, useContext } from "react";
import type {
    SupplierCategoryListItem, SupplierCategoryTreeNode, SupplierLookupItem,
    SupplierSetting, SupplierQuota, SupplierFilters
} from "@/types/suppliers";

export type SupplierViewMode = "table" | "grid";

export interface SuppliersContextValue {
    tenantSlug: string;
    isBootstrapped: boolean;

    // Filter and View State
    supplierViewMode: SupplierViewMode;
    setSupplierViewMode: (mode: SupplierViewMode) => void;

    // Caches for quick lookups across the module
    categories: SupplierCategoryListItem[];
    categoryTree: SupplierCategoryTreeNode[];
    settings: SupplierSetting[];
    quotas: SupplierQuota[];
    lookupCache: SupplierLookupItem[];

    // Global default filters (can be overridden locally)
    defaultFilters: SupplierFilters;
    setDefaultFilters: (filters: SupplierFilters) => void;
}

export const SuppliersContext = createContext<SuppliersContextValue | undefined>(undefined);

export const useSuppliersContext = () => {
    const context = useContext(SuppliersContext);
    if (!context) {
        throw new Error("useSuppliersContext must be used within a SuppliersProvider");
    }
    return context;
};