// frontend/src/pages/sales/FulfilmentsPage.tsx

import { useEffect, useState } from "react";
import { useSalesContext } from "@/contexts/sales";
import { useFulfilments } from "@/hooks/sales";
import { SalesPageHeader } from "@/components/sales/common";
import { FulfilmentList, FulfilmentFilters } from "@/components/sales/fulfilments";

export const FulfilmentsPage = () => {
    const { tenantSlug, orderViewMode } = useSalesContext();
    const { items, loading, fetchAll } = useFulfilments(tenantSlug);
    const [search, setSearch] = useState("");
    const [status, setStatus] = useState("");
    const [viewMode, setViewMode] = useState<"grid" | "table">(orderViewMode);

    useEffect(() => { fetchAll({ status: status ? [status as never] : undefined }).catch(() => undefined); }, [fetchAll, status]);

    return (
        <div className="sls-page sls-sales-root">
            <SalesPageHeader title="Fulfilments" description="Pick, pack, and prepare orders for dispatch" />
            <FulfilmentFilters searchTerm={search} onSearchChange={setSearch} statusFilter={status} onStatusChange={setStatus} viewMode={viewMode} onViewModeChange={setViewMode} />
            <FulfilmentList items={items} isLoading={loading} viewMode={viewMode} onView={(id) => console.log("view", id)} onStartPicking={(id) => console.log("start", id)} onViewDetail={(id) => console.log("detail", id)} />
        </div>
    );
};

export default FulfilmentsPage;