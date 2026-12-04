import type { Middleware } from "@reduxjs/toolkit";
import { logoutThunk, clearAuthData } from "@/store/accounts/slices/auth.slice";
import type { RootState } from "@/store/types";
import { ACCOUNTS_STORAGE_KEYS } from "@/constants/api/accounts";

export const warehouseMiddleware: Middleware = (store) => (next) => (action: any) => {
    if (action.type && action.type.startsWith("warehouse/") && action.type.endsWith("/rejected")) {
        if (action.payload && action.payload.status === 401) {
            const state = store.getState() as RootState;
            const tenantSlug = localStorage.getItem(ACCOUNTS_STORAGE_KEYS.tenantSlug);

            if (tenantSlug) {
                store.dispatch(logoutThunk({ tenantSlug }) as any).catch(() => {
                    store.dispatch(clearAuthData());
                });
            } else {
                store.dispatch(clearAuthData());
            }
        }
    }
    return next(action);
};