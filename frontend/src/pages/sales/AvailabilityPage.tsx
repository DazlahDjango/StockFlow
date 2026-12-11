// frontend/src/pages/sales/AvailabilityPage.tsx

import { useSalesContext } from "@/contexts/sales";
import { SalesPageHeader } from "@/components/sales/common";
import { AvailabilityCheckForm, AvailabilityBulkForm } from "@/components/sales/availability";

export const AvailabilityPage = () => {
    const { tenantSlug } = useSalesContext();

    return (
        <div className="sls-page sls-sales-root">
            <SalesPageHeader title="Inventory Availability" description="Check real-time stock availability for order fulfilment" />
            <div className="sls-grid sls-grid-cols-2 sls-mt-6">
                <AvailabilityCheckForm tenantSlug={tenantSlug} />
                <AvailabilityBulkForm tenantSlug={tenantSlug} />
            </div>
        </div>
    );
};

export default AvailabilityPage;