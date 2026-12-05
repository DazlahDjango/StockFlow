import { useCallback, useEffect } from "react";
import { useParams } from "react-router-dom";
import { useAppDispatch, useAppSelector } from "@/store/hooks";
import { clearContext, clearContextError, fetchTenantContext, slugChanged } from "@/store/tenants";
import {
    selectContextError,
    selectContextIsLoading,
    selectContextMembership,
    selectContextStatus,
    selectContextTenant,
    selectCurrentRole,
    selectIsAdmin,
    selectIsOwner,
    selectPermissions,
    selectTenantContext,
} from "@/store/tenants/selectors";
import type { TenantPermission } from "@/types/tenants";

export const useTenantSlug = (): string | null => {
    const { slug, tenantSlug, tenant_slug } = useParams<{
        slug: string;
        tenantSlug: string;
        tenant_slug: string;
    }>();
    return slug ?? tenantSlug ?? tenant_slug ?? null;
};

export const useTenantBootstrap = (): void => {
    const dispatch = useAppDispatch();
    const slug = useTenantSlug();
    useEffect(() => {
        if (slug) dispatch(slugChanged(slug));
    }, [dispatch, slug]);
};

export const useTenantContext = () => {
    const dispatch = useAppDispatch();
    const context = useAppSelector(selectTenantContext);
    const tenant = useAppSelector(selectContextTenant);
    const membership = useAppSelector(selectContextMembership);
    const role = useAppSelector(selectCurrentRole);
    const permissions = useAppSelector(selectPermissions);
    const status = useAppSelector(selectContextStatus);
    const error = useAppSelector(selectContextError);
    const isLoading = useAppSelector(selectContextIsLoading);
    const isOwner = useAppSelector(selectIsOwner);
    const isAdmin = useAppSelector(selectIsAdmin);
    const hasPermission = useCallback((permission: TenantPermission) => permissions.includes(permission), [permissions]);
    const hasAnyPermission = useCallback((list: TenantPermission[]) => list.some((permission) => permissions.includes(permission)), [permissions]);
    const hasAllPermissions = useCallback((list: TenantPermission[]) => list.every((permission) => permissions.includes(permission)), [permissions]);
    const load = useCallback((slug: string) => dispatch(fetchTenantContext(slug)).unwrap(), [dispatch]);
    const clear = useCallback(() => dispatch(clearContext()), [dispatch]);
    const clearError = useCallback(() => dispatch(clearContextError()), [dispatch]);

    return {
        data: { context, tenant, membership, role, permissions },
        flags: { isOwner, isAdmin },
        checks: { hasPermission, hasAnyPermission, hasAllPermissions },
        status,
        error,
        isLoading,
        actions: { load, clear, clearError },
    };
};