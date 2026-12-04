import React, { type ReactNode } from "react";
import StoreProvider from "./StoreProvider";
import QueryProvider from "./QueryProvider";
import ThemeProvider from "./ThemeProvider";
import ErrorBoundaryProvider from "./ErrorBoundaryProvider";
import { TenantProvider } from "./tenant/TenantProvider";
import { AccountsProvider } from "./accounts/AccountsProvider";

interface AppProvidersProps {
    children: ReactNode;
}

export const AppProviders: React.FC<AppProvidersProps> = ({ children }) => {
    return (
        <ErrorBoundaryProvider>
            <StoreProvider>
                <QueryProvider>
                    <ThemeProvider>
                        <TenantProvider>
                            <AccountsProvider>
                                {children}
                            </AccountsProvider>
                        </TenantProvider>
                    </ThemeProvider>
                </QueryProvider>
            </StoreProvider>
        </ErrorBoundaryProvider>
    );
};

export default AppProviders;