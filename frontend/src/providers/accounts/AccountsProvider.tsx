import React, { useEffect, type ReactNode } from "react";
import { useParams } from "react-router-dom";
import { AuthProvider, TenantProvider } from "@/contexts/accounts";
import { useProfile } from "@/hooks/accounts/useProfile";
import { usePreferences } from "@/hooks/accounts/usePreferences";
import { useCurrentUser } from "@/hooks/accounts/useCurrentUser";

interface AccountsProviderProps {
    children: ReactNode;
}

export const AccountsProvider = ({ children }: AccountsProviderProps) => {
    // Extract tenant from URL if present (e.g., /t/acme-corp/...)
    const { tenantSlug = "default" } = useParams<{ tenantSlug: string }>();

    const { isAuthenticated } = useCurrentUser();
    const { getProfile } = useProfile();
    const { getPreferences } = usePreferences();

    // Bootstrap global data when the user logs in or the app loads
    useEffect(() => {
        if (isAuthenticated) {
            // Fetch user profile and preferences in parallel
            Promise.all([
                getProfile(tenantSlug).catch(() => { }), // Catch to prevent unhandled rejections if endpoints fail
                getPreferences(tenantSlug).catch(() => { })
            ]);
        }
    }, [isAuthenticated, tenantSlug, getProfile, getPreferences]);

    return (
        <TenantProvider initialSlug={tenantSlug}>
            <AuthProvider tenantSlug={tenantSlug}>
                {children}
            </AuthProvider>
        </TenantProvider>
    );
};