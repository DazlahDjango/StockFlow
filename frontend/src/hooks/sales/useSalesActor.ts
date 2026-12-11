// frontend/src/hooks/sales/useSalesActor.ts

import { useCallback } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { setActor, clearActor, fetchSalesActor } from "@/store/sales";
import {
    selectSalesActor,
    selectSalesPolicies,
    selectSalesPermissions,
    selectSalesWarehouseIds,
    selectIsSalesAdmin,
    selectHasSalesPermission,
    selectHasAnySalesPermission,
    selectCanAccessSalesWarehouse,
} from "@/store/sales";
import type { SalesActor, SalesPermissionCode, SalesPolicySnapshot } from "@/types/sales";

export interface UseSalesActorResult {
    actor: SalesActor | null;
    policies: SalesPolicySnapshot | null;
    permissions: string[];
    warehouseIds: string[];
    isAdmin: boolean;
    can: (permission: SalesPermissionCode) => boolean;
    canAny: (permissions: SalesPermissionCode[]) => boolean;
    canAccessWarehouse: (warehouseId: string) => boolean;
    hydrate: (actor: SalesActor) => void;
    refresh: (tenantSlug: string) => Promise<void>;
    clear: () => void;
}

export const useSalesActor = (): UseSalesActorResult => {
    const dispatch = useAppDispatch();
    const actor = useAppSelector(selectSalesActor);
    const policies = useAppSelector(selectSalesPolicies);
    const permissions = useAppSelector(selectSalesPermissions);
    const warehouseIds = useAppSelector(selectSalesWarehouseIds);
    const isAdmin = useAppSelector(selectIsSalesAdmin);

    const can = useCallback((permission: SalesPermissionCode) => selectHasSalesPermission({ sales: { actor: { actor, policies, permissions, warehouseIds, isAdmin, loading: false, error: null, lastUpdated: null } } } as never, permission), [actor, policies, permissions, warehouseIds, isAdmin]);
    const canAny = useCallback((codes: SalesPermissionCode[]) => selectHasAnySalesPermission({ sales: { actor: { actor, policies, permissions, warehouseIds, isAdmin, loading: false, error: null, lastUpdated: null } } } as never, codes), [actor, policies, permissions, warehouseIds, isAdmin]);
    const canAccessWarehouse = useCallback((warehouseId: string) => selectCanAccessSalesWarehouse({ sales: { actor: { actor, policies, permissions, warehouseIds, isAdmin, loading: false, error: null, lastUpdated: null } } } as never, warehouseId), [actor, policies, permissions, warehouseIds, isAdmin]);

    const hydrate = useCallback((next: SalesActor) => dispatch(setActor(next)), [dispatch]);
    const refresh = useCallback(async (tenantSlug: string) => { await dispatch(fetchSalesActor({ tenantSlug })).unwrap(); }, [dispatch]);
    const clear = useCallback(() => dispatch(clearActor()), [dispatch]);

    return { actor, policies, permissions, warehouseIds, isAdmin, can, canAny, canAccessWarehouse, hydrate, refresh, clear };
};