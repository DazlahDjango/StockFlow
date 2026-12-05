// frontend/src/contexts/catalog/CatalogContext.tsx

import { createContext, useContext } from "react";
import type { Category, UnitOfMeasure } from "@/types/catalog";

export type CatalogViewMode = "list" | "grid" | "tree";

export interface CatalogContextValue {
    tenantSlug: string;
    activeCategoryId: string | null;
    setActiveCategoryId: (id: string | null) => void;
    productViewMode: CatalogViewMode;
    setProductViewMode: (mode: CatalogViewMode) => void;
    categories: Category[];
    unitsOfMeasure: UnitOfMeasure[];
    isBootstrapped: boolean;
}

export const CatalogContext = createContext<CatalogContextValue | null>(null);

export const useCatalogContext = (): CatalogContextValue => {
    const value = useContext(CatalogContext);
    if (!value) {
        throw new Error("useCatalogContext must be used within CatalogProvider");
    }
    return value;
};

export const useOptionalCatalogContext = (): CatalogContextValue | null => useContext(CatalogContext);