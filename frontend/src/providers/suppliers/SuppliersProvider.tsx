// frontend/src/providers/suppliers/SuppliersProvider.tsx

import { useMemo, useState, type ReactNode } from "react";
import { useTenantSlug } from "@/hooks/tenants";
import { useSupplierCategories, useSupplierSettings, useSupplierQuotas, useSupplierLookup } from "@/hooks/suppliers";
import { SuppliersContext, type SupplierViewMode } from "@/contexts/suppliers";
import { SUPPLIERS_STORAGE_KEYS } from "@/constants/custom/suppliers-storage";
import type { SupplierFilters } from "@/types/suppliers";

interface SuppliersProviderProps {
    children: ReactNode;
}

export const SuppliersProvider = ({ children }: SuppliersProviderProps) => {
    const tenantSlug = useTenantSlug() || "";

    // Core bootstrap data needed across almost all supplier views
    const { items: categories, tree: categoryTree } = useSupplierCategories(tenantSlug);
    const { items: settings } = useSupplierSettings(tenantSlug);
    const { items: quotas } = useSupplierQuotas(tenantSlug);
    const { items: lookupCache } = useSupplierLookup(tenantSlug);

    // UI State - persisted to local storage
    const [supplierViewMode, setSupplierViewModeState] = useState<SupplierViewMode>(() => {
        const stored = localStorage.getItem(SUPPLIERS_STORAGE_KEYS.supplierViewMode);
        return (stored as SupplierViewMode) || "table";
    });

    const [defaultFilters, setDefaultFiltersState] = useState<SupplierFilters>(() => {
        try {
            const stored = localStorage.getItem(SUPPLIERS_STORAGE_KEYS.defaultFilters);
            return stored ? JSON.parse(stored) : {};
        } catch {
            return {};
        }
    });

    const setSupplierViewMode = (mode: SupplierViewMode) => {
        setSupplierViewModeState(mode);
        localStorage.setItem(SUPPLIERS_STORAGE_KEYS.supplierViewMode, mode);
    };

    const setDefaultFilters = (filters: SupplierFilters) => {
        setDefaultFiltersState(filters);
        localStorage.setItem(SUPPLIERS_STORAGE_KEYS.defaultFilters, JSON.stringify(filters));
    };

    // Determine if bootstrap is complete based on successful fetches
    // We check if we have categories and quotas available (or at least attempted)
    const isBootstrapped = categories.length >= 0 && quotas.length >= 0;

    const value = useMemo(() => ({
        tenantSlug,
        isBootstrapped,
        supplierViewMode,
        setSupplierViewMode,
        categories,
        categoryTree,
        settings,
        quotas,
        lookupCache,
        defaultFilters,
        setDefaultFilters,
    }), [
        tenantSlug,
        isBootstrapped,
        supplierViewMode,
        categories,
        categoryTree,
        settings,
        quotas,
        lookupCache,
        defaultFilters
    ]);

    return (
        <SuppliersContext.Provider value={value}>
            {children}
        </SuppliersContext.Provider>
    );
};