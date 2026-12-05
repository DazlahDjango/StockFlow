import { MainLayout } from "@/layouts";
import { AccountsProvider } from "@/providers/accounts/AccountsProvider";
import { TenantProvider } from "./TenantProvider";

export const TenantScopedLayout = () => (
    <TenantProvider>
        <AccountsProvider>
            <MainLayout />
        </AccountsProvider>
    </TenantProvider>
);
