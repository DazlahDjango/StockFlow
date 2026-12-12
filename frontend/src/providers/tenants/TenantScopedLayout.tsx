import { MainLayout } from "@/layouts";
import { AccountsProvider } from "@/providers/accounts/AccountsProvider";
import { TenantProvider } from "./TenantProvider";
import { CatalogProvider } from "@/providers/catalog/CatalogProvider";
import { SalesProvider } from "@/providers/sales";
import { SuppliersProvider } from "@/providers/suppliers"; // <-- Import

export const TenantScopedLayout = () => (
    <TenantProvider>
        <AccountsProvider>
            <CatalogProvider>
                <SalesProvider>
                    <SuppliersProvider> {/* <-- Wrap here */}
                        <MainLayout />
                    </SuppliersProvider>
                </SalesProvider>
            </CatalogProvider>
        </AccountsProvider>
    </TenantProvider>
);