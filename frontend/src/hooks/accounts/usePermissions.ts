import { useCallback } from "react";
import { useAppDispatch, useAppSelector } from "@/store";
import {
    fetchPermissionsThunk,
    selectPermissionList,
    selectPermissionLoading,
    selectPermissionError
} from "@/store/accounts";

export const usePermissions = () => {
    const dispatch = useAppDispatch();

    const permissions = useAppSelector(selectPermissionList);
    const loading = useAppSelector(selectPermissionLoading);
    const error = useAppSelector(selectPermissionError);

    const listPermissions = useCallback((tenantSlug: string) => {
        return dispatch(fetchPermissionsThunk({ tenantSlug })).unwrap();
    }, [dispatch]);

    return {
        permissions, loading, error,
        listPermissions
    };
};

export default usePermissions;