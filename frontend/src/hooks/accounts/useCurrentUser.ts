import { useAppSelector } from "@/store";
import {
    selectCurrentUser,
    selectIsAuthenticated,
    selectUserPermissions,
    selectHasPermission,
    selectIsTenantAdmin
} from "@/store/accounts";

export const useCurrentUser = () => {
    const user = useAppSelector(selectCurrentUser);
    const isAuthenticated = useAppSelector(selectIsAuthenticated);
    const permissions = useAppSelector(selectUserPermissions);

    const hasPermission = (permission: string) => {
        return permissions.includes(permission);
    };

    return {
        user,
        isAuthenticated,
        permissions,
        hasPermission,
    };
};

export default useCurrentUser;