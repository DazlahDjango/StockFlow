// frontend/src/providers/catalog/CatalogProvider.tsx

import { useMemo, useState, type ReactNode } from "react";
import { useAppSelector } from "@/store/hooks";
import { useCategories, useUnitOfMeasure } from "@/hooks/catalog";
import { useTenantSlug } from "@/hooks/tenants";
import { CatalogContext, type CatalogViewMode } from "@/contexts/catalog";
import { CATALOG_STORAGE_KEYS } from "@/constants/api/catalog";
import { selectCategoryCount, selectUnitOfMeasureCount } from "@/store/catalog";

interface CatalogProviderProps {
    children: ReactNode;
}

export const CatalogProvider = ({ children }: CatalogProviderProps) => {
    const tenantSlug = useTenantSlug();

    // UI State
    const [activeCategoryId, setActiveCategoryIdState] = useState<string | null>(() => {
        return localStorage.getItem(CATALOG_STORAGE_KEYS.activeCategoryId) || null;
    });

    const [productViewMode, setProductViewModeState] = useState<CatalogViewMode>(() => {
        return (localStorage.getItem(CATALOG_STORAGE_KEYS.productListView) as CatalogViewMode) || "grid";
    });

    // Bootstrap data (Categories and UoMs are needed by almost all product forms)
    const { items: categories } = useCategories(tenantSlug || "");
    const { items: unitsOfMeasure } = useUnitOfMeasure(tenantSlug || "");

    const categoryCount = useAppSelector(selectCategoryCount);
    const uomCount = useAppSelector(selectUnitOfMeasureCount);

    // Consider bootstrapped if we have data or if the fetch completed (items.length > 0 or count > 0)
    const isBootstrapped = categoryCount >= 0 && uomCount >= 0;

    const setActiveCategoryId = (id: string | null) => {
        setActiveCategoryIdState(id);
        if (id) {
            localStorage.setItem(CATALOG_STORAGE_KEYS.activeCategoryId, id);
        } else {
            localStorage.removeItem(CATALOG_STORAGE_KEYS.activeCategoryId);
        }
    };

    const setProductViewMode = (mode: CatalogViewMode) => {
        setProductViewModeState(mode);
        localStorage.setItem(CATALOG_STORAGE_KEYS.productListView, mode);
    };

    const value = useMemo(() => ({
        tenantSlug: tenantSlug || "",
        activeCategoryId,
        setActiveCategoryId,
        productViewMode,
        setProductViewMode,
        categories,
        unitsOfMeasure,
        isBootstrapped,
    }), [tenantSlug, activeCategoryId, productViewMode, categories, unitsOfMeasure, isBootstrapped]);

    return (
        <CatalogContext.Provider value={value}>
            {children}
        </CatalogContext.Provider>
    );
};