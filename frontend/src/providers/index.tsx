import React, { type ReactNode } from "react";
import StoreProvider from "./StoreProvider";
import QueryProvider from "./QueryProvider";
import ThemeProvider from "./ThemeProvider";
import ErrorBoundaryProvider from "./ErrorBoundaryProvider";

interface AppProvidersProps {
    children: ReactNode;
}

export const AppProviders: React.FC<AppProvidersProps> = ({ children }) => {
    return (
        <ErrorBoundaryProvider>
            <StoreProvider>
                <QueryProvider>
                    <ThemeProvider>
                        {children}
                    </ThemeProvider>
                </QueryProvider>
            </StoreProvider>
        </ErrorBoundaryProvider>
    );
};

export default AppProviders;