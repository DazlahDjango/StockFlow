import { MainLayout } from "@/layouts";
import { AccountsProvider } from "@/providers/accounts/AccountsProvider";
import { TenantProvider } from "./TenantProvider";
import { CatalogProvider } from "@/providers/catalog/CatalogProvider";
import { SalesProvider } from "@/providers/sales";

export const TenantScopedLayout = () => (
    <TenantProvider>
        <AccountsProvider>
            <CatalogProvider>
                <SalesProvider>
                    <MainLayout />
                </SalesProvider>
            </CatalogProvider>
        </AccountsProvider>
    </TenantProvider>
);