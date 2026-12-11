// frontend/src/store/sales/selectors/actor.selectors.ts

import type { RootState } from "@/store/types";
import type { SalesPermissionCode } from "@/types/sales";

export const selectSalesActorState = (state: RootState) => state.sales.actor;
export const selectSalesActor = (state: RootState) => state.sales.actor.actor;
export const selectSalesPolicies = (state: RootState) => state.sales.actor.policies;
export const selectSalesPermissions = (state: RootState) => state.sales.actor.permissions;
export const selectSalesWarehouseIds = (state: RootState) => state.sales.actor.warehouseIds;
export const selectIsSalesAdmin = (state: RootState) => state.sales.actor.isAdmin;

export const selectHasSalesPermission = (state: RootState, permission: SalesPermissionCode): boolean => {
    if (state.sales.actor.isAdmin) return true;
    return state.sales.actor.permissions.includes(permission);
};

export const selectHasAnySalesPermission = (state: RootState, permissions: SalesPermissionCode[]): boolean => {
    if (state.sales.actor.isAdmin) return true;
    return permissions.some((p) => state.sales.actor.permissions.includes(p));
};

export const selectCanAccessSalesWarehouse = (state: RootState, warehouseId: string): boolean => {
    if (state.sales.actor.isAdmin || state.sales.actor.warehouseIds.length === 0) return true;
    return state.sales.actor.warehouseIds.includes(warehouseId);
};