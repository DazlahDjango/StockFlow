// frontend/src/providers/sales/SalesProvider.tsx

import { useEffect, useMemo, useState, type ReactNode } from "react";
import { useAppSelector } from "@/store/hooks";
import { useTenantSlug } from "@/hooks/tenants";
import { useSalesActor, useOrders, useCustomers } from "@/hooks/sales";
import { selectSalesActorState } from "@/store/sales";
import { SALES_STORAGE_KEYS } from "@/constants/api/sales";
import { SalesContext } from "@/contexts/sales";
import type { SalesOrderTab, SalesViewMode } from "@/contexts/sales";

interface SalesProviderProps {
    children: ReactNode;
}

export const SalesProvider = ({ children }: SalesProviderProps) => {
    const tenantSlug = useTenantSlug() ?? "";

    const [activeOrderTab, setActiveOrderTabState] = useState<SalesOrderTab>(() => {
        return (localStorage.getItem(SALES_STORAGE_KEYS.lastOrderFilters) as SalesOrderTab) || "all";
    });

    const [activeCustomerId, setActiveCustomerIdState] = useState<string | null>(() => {
        return localStorage.getItem(SALES_STORAGE_KEYS.lastCustomerFilters) || null;
    });

    const [orderViewMode, setOrderViewModeState] = useState<SalesViewMode>(() => {
        return (localStorage.getItem("stockflow.sales.order_view_mode") as SalesViewMode) || "table";
    });

    const [returnViewMode, setReturnViewModeState] = useState<SalesViewMode>(() => {
        return (localStorage.getItem("stockflow.sales.return_view_mode") as SalesViewMode) || "table";
    });

    const { actor, policies, isAdmin, can, canAccessWarehouse, refresh } = useSalesActor();
    const actorState = useAppSelector(selectSalesActorState);

    const { fetchAll: fetchOrders, items: orders } = useOrders(tenantSlug);
    const { fetchAll: fetchCustomers, items: customers } = useCustomers(tenantSlug);

    useEffect(() => {
        if (tenantSlug) {
            refresh(tenantSlug).catch(() => undefined);
        }
    }, [tenantSlug, refresh]);

    useEffect(() => {
        if (!tenantSlug || !actor) return;
        fetchOrders({}).catch(() => undefined);
        fetchCustomers({}).catch(() => undefined);
    }, [tenantSlug, actor, fetchOrders, fetchCustomers]);

    const setActiveOrderTab = (tab: SalesOrderTab) => {
        setActiveOrderTabState(tab);
        localStorage.setItem(SALES_STORAGE_KEYS.lastOrderFilters, tab);
    };

    const setActiveCustomerId = (id: string | null) => {
        setActiveCustomerIdState(id);
        if (id) localStorage.setItem(SALES_STORAGE_KEYS.lastCustomerFilters, id);
        else localStorage.removeItem(SALES_STORAGE_KEYS.lastCustomerFilters);
    };

    const setOrderViewMode = (mode: SalesViewMode) => {
        setOrderViewModeState(mode);
        localStorage.setItem("stockflow.sales.order_view_mode", mode);
    };

    const setReturnViewMode = (mode: SalesViewMode) => {
        setReturnViewModeState(mode);
        localStorage.setItem("stockflow.sales.return_view_mode", mode);
    };

    const isBootstrapped = actor !== null && !actorState.loading && orders !== undefined && customers !== undefined;

    const value = useMemo(() => ({
        tenantSlug,
        actor,
        policies,
        can,
        canAccessWarehouse,
        isAdmin,
        activeOrderTab,
        setActiveOrderTab,
        activeCustomerId,
        setActiveCustomerId,
        orderViewMode,
        setOrderViewMode,
        returnViewMode,
        setReturnViewMode,
        isBootstrapped,
    }), [
        tenantSlug,
        actor,
        policies,
        can,
        canAccessWarehouse,
        isAdmin,
        activeOrderTab,
        activeCustomerId,
        orderViewMode,
        returnViewMode,
        isBootstrapped,
    ]);

    return <SalesContext.Provider value={value}>{children}</SalesContext.Provider>;
};