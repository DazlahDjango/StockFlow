import React, { createContext, useContext, useState, type ReactNode } from "react";

interface TenantContextValue {
    activeTenantSlug: string;
    setActiveTenant: (slug: string) => void;
}

const TenantContext = createContext<TenantContextValue | undefined>(undefined);

interface TenantProviderProps {
    children: ReactNode;
    initialSlug: string;
}

export const TenantProvider = ({ children, initialSlug }: TenantProviderProps) => {
    const [activeTenantSlug, setActiveTenantSlug] = useState(initialSlug);

    const setActiveTenant = (slug: string) => {
        setActiveTenantSlug(slug);
        // Optionally, persist to localStorage or update the URL
        // window.location.href = `/t/${slug}/dashboard`;
    };

    return (
        <TenantContext.Provider value={{ activeTenantSlug, setActiveTenant }}>
            {children}
        </TenantContext.Provider>
    );
};

export const useTenantContext = () => {
    const context = useContext(TenantContext);
    if (!context) {
        throw new Error("useTenantContext must be used within a TenantProvider");
    }
    return context;
};