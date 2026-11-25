import { StoreProvider } from "./StoreProvider";
import { QueryProvider } from "./QueryProvider";
import { ThemeProvider } from "./ThemeProvider";
import { ErrorBoundaryProvider } from "./ErrorBoundaryProvider";
import { AccountsProvider } from "./accounts/AccountsProvider";
import { RouterProvider } from "./RouterProvider";

export const AppProviders = ({ children }: { children: React.ReactNode }) => {
    return (
        <StoreProvider>
            <QueryProvider>
                <ThemeProvider>
                    <ErrorBoundaryProvider>
                        <AccountsProvider>
                            <RouterProvider>
                                {children}
                            </RouterProvider>
                        </AccountsProvider>
                    </ErrorBoundaryProvider>
                </ThemeProvider>
            </QueryProvider>
        </StoreProvider>
    );
};