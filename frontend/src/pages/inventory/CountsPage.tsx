import { type FC, useState } from "react";
import { useTenantSlug } from "@/hooks/tenants";
import { useCounts } from "@/hooks/inventory";
import { useInventoryContext } from "@/contexts/inventory";
import { CountList, CountFilters, CountCreateForm, CountEntryForm, CountReviewDialog, CountPostDialog, CountCancelDialog } from "@/components/inventory/counts";
import { InventoryPagination, InventoryScopeGuard } from "@/components/inventory/common";
import type { StockCount } from "@/types/inventory";
import { Plus, LayoutGrid, List } from "lucide-react";

export const CountsPage: FC = () => {
    const tenantSlug = useTenantSlug() ?? "";
    const { viewMode, setViewMode } = useInventoryContext();
    const { counts, loading, meta, load } = useCounts(tenantSlug);

    const [search, setSearch] = useState("");
    const [statusFilter, setStatusFilter] = useState("");

    const [isCreateOpen, setIsCreateOpen] = useState(false);
    const [entryTarget, setEntryTarget] = useState<StockCount | null>(null);
    const [reviewTarget, setReviewTarget] = useState<StockCount | null>(null);
    const [postTarget, setPostTarget] = useState<StockCount | null>(null);
    const [cancelTarget, setCancelTarget] = useState<StockCount | null>(null);

    const filteredCounts = counts.filter(c => {
        if (search && !c.warehouse.toLowerCase().includes(search.toLowerCase())) return false;
        if (statusFilter && c.status !== statusFilter) return false;
        return true;
    });

    return (
        <InventoryScopeGuard>
            <div className="inv-page-container inv-flex inv-flex-col inv-gap-6">
                <div className="inv-flex inv-justify-between inv-items-center">
                    <div>
                        <h1 className="inv-heading-1">Stock Counts</h1>
                        <p className="inv-text-secondary inv-mt-1">Conduct physical inventory counts and reconcile variances.</p>
                    </div>
                    <div className="inv-flex inv-gap-2">
                        <button className="inv-btn inv-btn-secondary" onClick={() => setViewMode(viewMode === "table" ? "card" : "table")}>
                            {viewMode === "table" ? <LayoutGrid size={16} /> : <List size={16} />}
                        </button>
                        <button className="inv-btn inv-btn-primary" onClick={() => setIsCreateOpen(true)}>
                            <Plus size={16} /> Open Count
                        </button>
                    </div>
                </div>

                <CountFilters search={search} onSearchChange={setSearch} statusFilter={statusFilter} onStatusChange={setStatusFilter} />

                <CountList counts={filteredCounts} viewMode={viewMode} loading={loading} />

                <InventoryPagination
                    page={meta.page} totalPages={meta.totalPages} totalCount={meta.totalCount}
                    hasNext={meta.next !== null} hasPrevious={meta.previous !== null}
                    onPageChange={(_p) => load()}
                />

                {isCreateOpen && (
                    <div className="inv-dialog-overlay">
                        <div className="inv-dialog-content">
                            <h3 className="inv-dialog-title inv-mb-4">Open Count Session</h3>
                            <CountCreateForm tenantSlug={tenantSlug} onSuccess={() => setIsCreateOpen(false)} onCancel={() => setIsCreateOpen(false)} />
                        </div>
                    </div>
                )}

                {entryTarget && (
                    <div className="inv-dialog-overlay">
                        <div className="inv-dialog-content inv-max-w-2xl">
                            <h3 className="inv-dialog-title inv-mb-4">Record Counts</h3>
                            <CountEntryForm tenantSlug={tenantSlug} count={entryTarget} onSuccess={() => setEntryTarget(null)} onCancel={() => setEntryTarget(null)} />
                        </div>
                    </div>
                )}

                <CountReviewDialog tenantSlug={tenantSlug} count={reviewTarget} onClose={() => setReviewTarget(null)} onSuccess={() => setReviewTarget(null)} />
                <CountPostDialog tenantSlug={tenantSlug} count={postTarget} onClose={() => setPostTarget(null)} onSuccess={() => setPostTarget(null)} />
                <CountCancelDialog tenantSlug={tenantSlug} count={cancelTarget} onClose={() => setCancelTarget(null)} onSuccess={() => setCancelTarget(null)} />
            </div>
        </InventoryScopeGuard>
    );
};

export default CountsPage;