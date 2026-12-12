import { MainLayout } from "@/layouts";
import { AccountsProvider } from "@/providers/accounts/AccountsProvider";
import { TenantProvider } from "./TenantProvider";
import { CatalogProvider } from "@/providers/catalog/CatalogProvider";
import { SalesProvider } from "@/providers/sales";
import { SuppliersProvider } from "@/providers/suppliers";
import { ProcurementProvider } from "@/providers/procurement";

export const TenantScopedLayout = () => (
    <TenantProvider>
        <AccountsProvider>
            <CatalogProvider>
                <SalesProvider>
                    <SuppliersProvider>
                        <ProcurementProvider>
                            <MainLayout />
                        </ProcurementProvider>
                    </SuppliersProvider>
                </SalesProvider>
            </CatalogProvider>
        </AccountsProvider>
    </TenantProvider>
);