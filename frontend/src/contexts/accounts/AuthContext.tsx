import React, { createContext, useContext, useMemo, type ReactNode } from "react";
import { useNavigate, useLocation } from "react-router-dom";
import { useAuth } from "@/hooks/accounts/useAuth";
import { useCurrentUser } from "@/hooks/accounts/useCurrentUser";
import type { User } from "@/types/accounts";

interface AuthContextValue {
    tenantSlug: string;
    user: User | null;
    isAuthenticated: boolean;
    isMfaPending: boolean;
    login: (email: string, password: string) => Promise<void>;
    logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

interface AuthProviderProps {
    children: ReactNode;
    tenantSlug: string; // Passed from the router (e.g., /t/:tenantSlug/...)
}

export const AuthProvider = ({ children, tenantSlug }: AuthProviderProps) => {
    const navigate = useNavigate();
    const location = useLocation();

    const {
        user,
        isAuthenticated,
        isMfaPending,
        login: reduxLogin,
        logout: reduxLogout
    } = useAuth();

    // Wrap the Redux login to handle navigation
    const login = async (email: string, password: string) => {
        try {
            const response = await reduxLogin(tenantSlug, { email, password });

            // If MFA is required, route to MFA verify page
            if (response.mfa_required) {
                navigate(`/t/${tenantSlug}/accounts/mfa-verify`);
            } else {
                // Otherwise, go to dashboard
                navigate(`/t/${tenantSlug}/dashboard`);
            }
        } catch (error) {
            // Error is handled by the form component displaying the Redux error
            throw error;
        }
    };

    const logout = async () => {
        await reduxLogout(tenantSlug);
        navigate(`/t/${tenantSlug}/accounts/login`);
    };

    const value = useMemo(() => ({
        tenantSlug,
        user,
        isAuthenticated,
        isMfaPending,
        login,
        logout
    }), [tenantSlug, user, isAuthenticated, isMfaPending]);

    return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

export const useAuthContext = () => {
    const context = useContext(AuthContext);
    if (!context) {
        throw new Error("useAuthContext must be used within an AuthProvider");
    }
    return context;
};