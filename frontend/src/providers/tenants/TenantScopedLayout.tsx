import { MainLayout } from "@/layouts";
import { AccountsProvider } from "@/providers/accounts/AccountsProvider";
import { TenantProvider } from "./TenantProvider";
import { CatalogProvider } from "@/providers/catalog/CatalogProvider";

export const TenantScopedLayout = () => (
    <TenantProvider>
        <AccountsProvider>
            <CatalogProvider>
                <MainLayout />
            </CatalogProvider>
        </AccountsProvider>
    </TenantProvider>
);