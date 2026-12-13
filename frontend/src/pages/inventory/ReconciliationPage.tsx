import { type FC } from "react";
import { useTenantSlug } from "@/hooks/tenants";
import { ReconciliationDashboard } from "@/components/inventory/reconciliation";
import { InventoryScopeGuard } from "@/components/inventory/common";

export const ReconciliationPage: FC = () => {
    const tenantSlug = useTenantSlug() ?? "";

    return (
        <InventoryScopeGuard>
            <div className="inv-page-container">
                <ReconciliationDashboard tenantSlug={tenantSlug} />
            </div>
        </InventoryScopeGuard>
    );
};

export default ReconciliationPage;