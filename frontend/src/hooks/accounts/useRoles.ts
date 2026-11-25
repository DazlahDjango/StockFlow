import { useCallback } from "react";
import { useAppDispatch, useAppSelector } from "@/store";
import {
    fetchRolesThunk,
    createRoleThunk,
    updateRoleThunk,
    deleteRoleThunk,
    selectRoleList,
    selectRoleLoading,
    selectRoleSubmitting,
    selectRoleError
} from "@/store/accounts";
import type { RoleCreatePayload, RoleUpdatePayload } from "@/types/accounts";

export const useRoles = () => {
    const dispatch = useAppDispatch();

    const roles = useAppSelector(selectRoleList);
    const loading = useAppSelector(selectRoleLoading);
    const submitting = useAppSelector(selectRoleSubmitting);
    const error = useAppSelector(selectRoleError);

    const listRoles = useCallback((tenantSlug: string) => {
        return dispatch(fetchRolesThunk({ tenantSlug })).unwrap();
    }, [dispatch]);

    const createRole = useCallback((tenantSlug: string, payload: RoleCreatePayload) => {
        return dispatch(createRoleThunk({ tenantSlug, payload })).unwrap();
    }, [dispatch]);

    const updateRole = useCallback((tenantSlug: string, roleId: string, payload: RoleUpdatePayload) => {
        return dispatch(updateRoleThunk({ tenantSlug, roleId, payload })).unwrap();
    }, [dispatch]);

    const deleteRole = useCallback((tenantSlug: string, roleId: string) => {
        return dispatch(deleteRoleThunk({ tenantSlug, roleId })).unwrap();
    }, [dispatch]);

    return {
        roles, loading, submitting, error,
        listRoles, createRole, updateRole, deleteRole
    };
};

export default useRoles;