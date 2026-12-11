// frontend/src/pages/sales/DispatchesPage.tsx

import { useEffect, useState } from "react";
import { useSalesContext } from "@/contexts/sales";
import { useDispatches } from "@/hooks/sales";
import { SalesPageHeader, SalesDrawer } from "@/components/sales/common";
import { DispatchList, DispatchFilters, DispatchInTransitDialog } from "@/components/sales/dispatches";

export const DispatchesPage = () => {
    const { tenantSlug, orderViewMode } = useSalesContext();
    const { items, loading, fetchAll } = useDispatches(tenantSlug);
    const [search, setSearch] = useState("");
    const [status, setStatus] = useState("");
    const [viewMode, setViewMode] = useState<"grid" | "table">(orderViewMode);
    const [inTransitId, setInTransitId] = useState<string | null>(null);

    useEffect(() => { fetchAll({ status: status ? [status as never] : undefined }).catch(() => undefined); }, [fetchAll, status]);

    return (
        <div className="sls-page sls-sales-root">
            <SalesPageHeader title="Dispatches" description="Track outbound shipments and deliveries" />
            <DispatchFilters searchTerm={search} onSearchChange={setSearch} statusFilter={status} onStatusChange={setStatus} viewMode={viewMode} onViewModeChange={setViewMode} />
            <DispatchList items={items} isLoading={loading} viewMode={viewMode} onView={(id) => console.log("view", id)} onMarkInTransit={setInTransitId} />
            {inTransitId && <DispatchInTransitDialog tenantSlug={tenantSlug} dispatchId={inTransitId} isOpen onClose={() => setInTransitId(null)} onSuccess={() => { setInTransitId(null); fetchAll({}).catch(() => undefined); }} />}
        </div>
    );
};

export default DispatchesPage;