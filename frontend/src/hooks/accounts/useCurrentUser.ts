import { useAppSelector } from "@/store";
import {
    selectCurrentUser,
    selectAuthScope,
    selectAuthTenantSlug,
    selectAuthInitialized,
    selectIsAuthenticated,
    selectUserPermissions,
} from "@/store/accounts";

export const useCurrentUser = () => {
    const user = useAppSelector(selectCurrentUser);
    const isAuthenticated = useAppSelector(selectIsAuthenticated);
    const authScope = useAppSelector(selectAuthScope);
    const tenantSlug = useAppSelector(selectAuthTenantSlug);
    const authInitialized = useAppSelector(selectAuthInitialized);
    const permissions = useAppSelector(selectUserPermissions);

    const hasPermission = (permission: string) => {
        return permissions.includes(permission);
    };

    return {
        user,
        isAuthenticated,
        authScope,
        tenantSlug,
        authInitialized,
        permissions,
        hasPermission,
    };
};

export default useCurrentUser;