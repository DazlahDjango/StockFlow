import React, { useEffect, type ReactNode } from "react";
import { useCurrentUser } from "@/hooks/accounts/useCurrentUser";
import { useProfile } from "@/hooks/accounts/useProfile";
import { usePreferences } from "@/hooks/accounts/usePreferences";
import { useTenantSlug } from "@/hooks/tenants";

interface AccountsProviderProps {
    children: ReactNode;
}

export const AccountsProvider: React.FC<AccountsProviderProps> = ({ children }) => {
    const tenantSlug = useTenantSlug();
    const { isAuthenticated } = useCurrentUser();
    const { getProfile } = useProfile();
    const { getPreferences } = usePreferences();

    useEffect(() => {
        if (!isAuthenticated || !tenantSlug) {
            return;
        }

        void Promise.all([getProfile(tenantSlug), getPreferences(tenantSlug)]).catch((error: unknown) => {
            console.error("Failed to load account profile and preferences.", error);
        });
    }, [isAuthenticated, tenantSlug, getProfile, getPreferences]);

    return <>{children}</>;
};

export default AccountsProvider;