// frontend/src/contexts/sales/SalesContext.tsx

import { createContext, useContext } from "react";
import type { SalesActor, SalesPolicySnapshot, SalesPermissionCode } from "@/types/sales";
import type { SalesViewMode, SalesOrderTab } from "./types";

export interface SalesContextValue {
    tenantSlug: string;
    actor: SalesActor | null;
    policies: SalesPolicySnapshot | null;
    can: (permission: SalesPermissionCode) => boolean;
    canAccessWarehouse: (warehouseId: string) => boolean;
    isAdmin: boolean;

    activeOrderTab: SalesOrderTab;
    setActiveOrderTab: (tab: SalesOrderTab) => void;

    activeCustomerId: string | null;
    setActiveCustomerId: (id: string | null) => void;

    orderViewMode: SalesViewMode;
    setOrderViewMode: (mode: SalesViewMode) => void;

    returnViewMode: SalesViewMode;
    setReturnViewMode: (mode: SalesViewMode) => void;

    isBootstrapped: boolean;
}

export const SalesContext = createContext<SalesContextValue | null>(null);

export const useSalesContext = (): SalesContextValue => {
    const ctx = useContext(SalesContext);
    if (!ctx) throw new Error("useSalesContext must be used inside SalesProvider");
    return ctx;
};