// frontend/src/pages/sales/ReturnsPage.tsx

import { useEffect, useState } from "react";
import { Plus } from "lucide-react";
import { useSalesContext } from "@/contexts/sales";
import { useReturns } from "@/hooks/sales";
import { SalesPageHeader, SalesDrawer } from "@/components/sales/common";
import { ReturnList, ReturnFilters, ReturnCreateForm, ReturnApproveDialog } from "@/components/sales/returns";

export const ReturnsPage = () => {
    const { tenantSlug, orderViewMode } = useSalesContext();
    const { items, loading, fetchAll } = useReturns(tenantSlug);
    const [search, setSearch] = useState("");
    const [status, setStatus] = useState("");
    const [viewMode, setViewMode] = useState<"grid" | "table">(orderViewMode);
    const [createOpen, setCreateOpen] = useState(false);
    const [approveId, setApproveId] = useState<string | null>(null);
    const [createOrderId, setCreateOrderId] = useState("");

    useEffect(() => { fetchAll({ status: status ? [status as never] : undefined }).catch(() => undefined); }, [fetchAll, status]);

    return (
        <div className="sls-page sls-sales-root">
            <SalesPageHeader title="Returns" description="Process customer returns, restocking, and refunds" actions={<button className="sls-btn sls-btn-primary" onClick={() => setCreateOpen(true)}><Plus size={16} /> New Return</button>} />
            <ReturnFilters searchTerm={search} onSearchChange={setSearch} statusFilter={status} onStatusChange={setStatus} viewMode={viewMode} onViewModeChange={setViewMode} />
            <ReturnList items={items} isLoading={loading} viewMode={viewMode} onView={(id) => console.log("view", id)} onApprove={setApproveId} />
            <SalesDrawer isOpen={createOpen} onClose={() => setCreateOpen(false)} title="Create Return" size="lg">
                <div className="sls-mb-4">
                    <label className="sls-form-label">Order ID</label>
                    <input className="sls-input" value={createOrderId} onChange={(e) => setCreateOrderId(e.target.value)} placeholder="Order ID" />
                </div>
                {createOrderId && <ReturnCreateForm tenantSlug={tenantSlug} orderId={createOrderId} onSuccess={() => { setCreateOpen(false); setCreateOrderId(""); fetchAll({}).catch(() => undefined); }} onCancel={() => setCreateOpen(false)} />}
            </SalesDrawer>
            {approveId && <ReturnApproveDialog tenantSlug={tenantSlug} returnId={approveId} isOpen onClose={() => setApproveId(null)} onSuccess={() => { setApproveId(null); fetchAll({}).catch(() => undefined); }} />}
        </div>
    );
};

export default ReturnsPage;