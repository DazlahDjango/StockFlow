import { type FC, useState } from "react";
import { useTenantSlug } from "@/hooks/tenants";
import { useAdjustments } from "@/hooks/inventory";
import { useInventoryContext } from "@/contexts/inventory";
import { AdjustmentList, AdjustmentFilters, AdjustmentCreateForm, AdjustmentApproveDialog, AdjustmentRejectDialog, AdjustmentPostDialog } from "@/components/inventory/adjustments";
import { InventoryPagination, InventoryScopeGuard } from "@/components/inventory/common";
import type { StockAdjustment } from "@/types/inventory";
import { Plus, LayoutGrid, List } from "lucide-react";

export const AdjustmentsPage: FC = () => {
    const tenantSlug = useTenantSlug() ?? "";
    const { viewMode, setViewMode } = useInventoryContext();
    const { adjustments, loading, meta, load } = useAdjustments(tenantSlug);

    const [search, setSearch] = useState("");
    const [statusFilter, setStatusFilter] = useState("");

    const [isCreateOpen, setIsCreateOpen] = useState(false);
    const [approveTarget, setApproveTarget] = useState<StockAdjustment | null>(null);
    const [rejectTarget, setRejectTarget] = useState<StockAdjustment | null>(null);
    const [postTarget, setPostTarget] = useState<StockAdjustment | null>(null);

    const filteredAdjustments = adjustments.filter(a => {
        if (search && !a.warehouse.toLowerCase().includes(search.toLowerCase())) return false;
        if (statusFilter && a.status !== statusFilter) return false;
        return true;
    });

    return (
        <InventoryScopeGuard>
            <div className="inv-page-container inv-flex inv-flex-col inv-gap-6">
                <div className="inv-flex inv-justify-between inv-items-center">
                    <div>
                        <h1 className="inv-heading-1">Stock Adjustments</h1>
                        <p className="inv-text-secondary inv-mt-1">Correct stock levels for damage, discrepancies, or write-offs.</p>
                    </div>
                    <div className="inv-flex inv-gap-2">
                        <button className="inv-btn inv-btn-secondary" onClick={() => setViewMode(viewMode === "table" ? "card" : "table")}>
                            {viewMode === "table" ? <LayoutGrid size={16} /> : <List size={16} />}
                        </button>
                        <button className="inv-btn inv-btn-primary" onClick={() => setIsCreateOpen(true)}>
                            <Plus size={16} /> New Adjustment
                        </button>
                    </div>
                </div>

                <AdjustmentFilters search={search} onSearchChange={setSearch} statusFilter={statusFilter} onStatusChange={setStatusFilter} />

                <AdjustmentList adjustments={filteredAdjustments} viewMode={viewMode} loading={loading} />

                <InventoryPagination
                    page={meta.page} totalPages={meta.totalPages} totalCount={meta.totalCount}
                    hasNext={meta.next !== null} hasPrevious={meta.previous !== null}
                    onPageChange={(_p) => load()}
                />

                {isCreateOpen && (
                    <div className="inv-dialog-overlay">
                        <div className="inv-dialog-content inv-max-w-2xl">
                            <h3 className="inv-dialog-title inv-mb-4">Create Adjustment</h3>
                            <AdjustmentCreateForm tenantSlug={tenantSlug} onSuccess={() => setIsCreateOpen(false)} onCancel={() => setIsCreateOpen(false)} />
                        </div>
                    </div>
                )}

                <AdjustmentApproveDialog tenantSlug={tenantSlug} adjustment={approveTarget} onClose={() => setApproveTarget(null)} onSuccess={() => setApproveTarget(null)} />
                <AdjustmentRejectDialog tenantSlug={tenantSlug} adjustment={rejectTarget} onClose={() => setRejectTarget(null)} onSuccess={() => setRejectTarget(null)} />
                <AdjustmentPostDialog tenantSlug={tenantSlug} adjustment={postTarget} onClose={() => setPostTarget(null)} onSuccess={() => setPostTarget(null)} />
            </div>
        </InventoryScopeGuard>
    );
};

export default AdjustmentsPage;