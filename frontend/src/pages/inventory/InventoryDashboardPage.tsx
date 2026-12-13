import { type FC } from "react";
import { useTenantSlug } from "@/hooks/tenants";
import { InventoryDashboard } from "@/components/inventory/dashboard/InventoryDashboard";
import { InventoryScopeGuard } from "@/components/inventory/common";

export const InventoryDashboardPage: FC = () => {
    const tenantSlug = useTenantSlug() ?? "";

    return (
        <InventoryScopeGuard>
            <div className="inv-page-container">
                <InventoryDashboard tenantSlug={tenantSlug} />
            </div>
        </InventoryScopeGuard>
    );
};

export default InventoryDashboardPage;