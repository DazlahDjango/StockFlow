import React, { useEffect, type ReactNode } from "react";
import { useParams } from "react-router-dom";
import { useCurrentUser } from "@/hooks/accounts/useCurrentUser";
import { useProfile } from "@/hooks/accounts/useProfile";
import { usePreferences } from "@/hooks/accounts/usePreferences";

interface AccountsProviderProps {
    children: ReactNode;
}

export const AccountsProvider: React.FC<AccountsProviderProps> = ({ children }) => {
    const { tenantSlug = "default" } = useParams<{ tenantSlug: string }>();

    const { isAuthenticated } = useCurrentUser();
    const { getProfile } = useProfile();
    const { getPreferences } = usePreferences();

    useEffect(() => {
        if (isAuthenticated) {
            // Bootstrap global data in parallel so the UI doesn't waterfall
            Promise.all([
                getProfile(tenantSlug).catch(() => { }), // Silently catch to avoid crashing if unset
                getPreferences(tenantSlug).catch(() => { })
            ]);
        }
    }, [isAuthenticated, tenantSlug, getProfile, getPreferences]);

    return <>{children}</>;
};

export default AccountsProvider;