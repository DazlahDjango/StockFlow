import { useCallback, useEffect, useMemo, useState, type ReactNode } from "react";
import { useAppSelector } from "@/store/hooks";
import { useTenantSlug } from "@/hooks/tenants";
import { useReasons, useBalances } from "@/hooks/inventory";
import { selectActiveReasons, selectBalancesWithAvailableStock } from "@/store/inventory";
import { InventoryContext, type InventoryViewMode } from "@/contexts/inventory";
import { INVENTORY_STORAGE_KEYS } from "@/constants/custom/inventory";

interface InventoryProviderProps {
    children: ReactNode;
}

export const InventoryProvider = ({ children }: InventoryProviderProps) => {
    const tenantSlug = useTenantSlug() ?? "";
    const [bootstrappedTenant, setBootstrappedTenant] = useState<string | null>(null);

    const [viewMode, setViewModeState] = useState<InventoryViewMode>(() => {
        if (typeof window === "undefined") {
            return "table";
        }
        const stored = window.localStorage.getItem(INVENTORY_STORAGE_KEYS.viewMode);
        return stored === "card" ? "card" : "table";
    });

    const [activeWarehouseId, setActiveWarehouseIdState] = useState<string | null>(() => {
        if (typeof window === "undefined") {
            return null;
        }
        return window.localStorage.getItem(INVENTORY_STORAGE_KEYS.activeWarehouseId);
    });

    const { load: loadReasons } = useReasons(tenantSlug, undefined, { autoLoad: false });
    const { load: loadBalances } = useBalances(tenantSlug, undefined, { autoLoad: false });

    const activeReasons = useAppSelector(selectActiveReasons);
    const lowStockBalances = useAppSelector(selectBalancesWithAvailableStock);

    const isBootstrapped = Boolean(tenantSlug) && bootstrappedTenant === tenantSlug;

    useEffect(() => {
        if (!tenantSlug) {
            setBootstrappedTenant(null);
            return;
        }

        let isCurrentTenant = true;
        setBootstrappedTenant(null);
        void Promise.all([loadReasons(), loadBalances()]).then(() => {
            if (isCurrentTenant) setBootstrappedTenant(tenantSlug);
        });

        return () => {
            isCurrentTenant = false;
        };
    }, [tenantSlug, loadReasons, loadBalances]);

    const setViewMode = useCallback((mode: InventoryViewMode) => {
        setViewModeState(mode);
        if (typeof window !== "undefined") {
            window.localStorage.setItem(INVENTORY_STORAGE_KEYS.viewMode, mode);
        }
    }, []);

    const setActiveWarehouseId = useCallback((id: string | null) => {
        setActiveWarehouseIdState(id);
        if (typeof window !== "undefined") {
            if (id) {
                window.localStorage.setItem(INVENTORY_STORAGE_KEYS.activeWarehouseId, id);
            } else {
                window.localStorage.removeItem(INVENTORY_STORAGE_KEYS.activeWarehouseId);
            }
        }
    }, []);

    const value = useMemo(() => ({
        tenantSlug,
        viewMode,
        setViewMode,
        activeWarehouseId,
        setActiveWarehouseId,
        isBootstrapped,
        activeReasons,
        lowStockBalances,
        availability: null,
    }), [tenantSlug, viewMode, setViewMode, activeWarehouseId, setActiveWarehouseId, isBootstrapped, activeReasons, lowStockBalances]);

    return (
        <InventoryContext.Provider value={value}>
            {children}
        </InventoryContext.Provider>
    );
};