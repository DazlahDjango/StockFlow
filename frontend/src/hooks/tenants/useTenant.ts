import { useCallback } from "react";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import {
    activateTenantThunk,
    archiveTenantThunk,
    clearCurrentTenant,
    clearTenantError,
    createTenantThunk,
    fetchTenant,
    fetchTenants,
    suspendTenantThunk,
    transferOwnershipThunk,
    updateTenantThunk,
} from "@/store/tenants";
import {
    selectCurrentTenant,
    selectTenantError,
    selectTenantIsLoading,
    selectTenantItems,
    selectTenantStatus,
} from "@/store/tenants/selectors";
import type { CreateTenantDto, TransferOwnershipDto, UpdateTenantDto } from "@/types/tenants";

export const useTenant = () => {
    const dispatch = useAppDispatch();
    const items = useAppSelector(selectTenantItems);
    const current = useAppSelector(selectCurrentTenant);
    const status = useAppSelector(selectTenantStatus);
    const error = useAppSelector(selectTenantError);
    const isLoading = useAppSelector(selectTenantIsLoading);

    const list = useCallback(() => dispatch(fetchTenants()).unwrap(), [dispatch]);

    const load = useCallback((slug: string) => dispatch(fetchTenant(slug)).unwrap(), [dispatch]);

    const create = useCallback((payload: CreateTenantDto) => dispatch(createTenantThunk(payload)).unwrap(), [dispatch]);

    const update = useCallback((slug: string, payload: UpdateTenantDto) => dispatch(updateTenantThunk({ slug, payload })).unwrap(), [dispatch]);

    const activate = useCallback((slug: string) => dispatch(activateTenantThunk(slug)).unwrap(), [dispatch]);

    const suspend = useCallback((slug: string) => dispatch(suspendTenantThunk(slug)).unwrap(), [dispatch]);

    const archive = useCallback((slug: string) => dispatch(archiveTenantThunk(slug)).unwrap(), [dispatch]);

    const transferOwnership = useCallback((slug: string, payload: TransferOwnershipDto) => dispatch(transferOwnershipThunk({ slug, payload })).unwrap(), [dispatch]);

    const clearCurrent = useCallback(() => dispatch(clearCurrentTenant()), [dispatch]);

    const clearError = useCallback(() => dispatch(clearTenantError()), [dispatch]);

    return {
        data: { items, current },
        status,
        error,
        isLoading,
        actions: { list, load, create, update, activate, suspend, archive, transferOwnership, clearCurrent, clearError },
    };
};