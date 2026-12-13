import { type FC, useState } from "react";
import { useTenantSlug } from "@/hooks/tenants";
import { useTransfers } from "@/hooks/inventory";
import { useInventoryContext } from "@/contexts/inventory";
import { TransferList, TransferFilters, TransferCreateForm, TransferApproveDialog, TransferCompleteDialog, TransferCancelDialog } from "@/components/inventory/transfers";
import { InventoryPagination, InventoryScopeGuard } from "@/components/inventory/common";
import type { StockTransfer } from "@/types/inventory";
import { Plus, LayoutGrid, List } from "lucide-react";

export const TransfersPage: FC = () => {
    const tenantSlug = useTenantSlug() ?? "";
    const { viewMode, setViewMode } = useInventoryContext();
    const { transfers, loading, meta, load } = useTransfers(tenantSlug);

    const [search, setSearch] = useState("");
    const [statusFilter, setStatusFilter] = useState("");

    const [isCreateOpen, setIsCreateOpen] = useState(false);
    const [approveTarget, setApproveTarget] = useState<StockTransfer | null>(null);
    const [completeTarget, setCompleteTarget] = useState<StockTransfer | null>(null);
    const [cancelTarget, setCancelTarget] = useState<StockTransfer | null>(null);

    const filteredTransfers = transfers.filter(t => {
        if (search && !t.source_warehouse.toLowerCase().includes(search.toLowerCase()) && !t.destination_warehouse.toLowerCase().includes(search.toLowerCase())) return false;
        if (statusFilter && t.status !== statusFilter) return false;
        return true;
    });

    return (
        <InventoryScopeGuard>
            <div className="inv-page-container inv-flex inv-flex-col inv-gap-6">
                <div className="inv-flex inv-justify-between inv-items-center">
                    <div>
                        <h1 className="inv-heading-1">Stock Transfers</h1>
                        <p className="inv-text-secondary inv-mt-1">Move inventory between warehouses and locations.</p>
                    </div>
                    <div className="inv-flex inv-gap-2">
                        <button className="inv-btn inv-btn-secondary" onClick={() => setViewMode(viewMode === "table" ? "card" : "table")}>
                            {viewMode === "table" ? <LayoutGrid size={16} /> : <List size={16} />}
                        </button>
                        <button className="inv-btn inv-btn-primary" onClick={() => setIsCreateOpen(true)}>
                            <Plus size={16} /> New Transfer
                        </button>
                    </div>
                </div>

                <TransferFilters search={search} onSearchChange={setSearch} statusFilter={statusFilter} onStatusChange={setStatusFilter} />

                <TransferList transfers={filteredTransfers} viewMode={viewMode} loading={loading} />

                <InventoryPagination
                    page={meta.page} totalPages={meta.totalPages} totalCount={meta.totalCount}
                    hasNext={meta.next !== null} hasPrevious={meta.previous !== null}
                    onPageChange={(_p) => load()}
                />

                {isCreateOpen && (
                    <div className="inv-dialog-overlay">
                        <div className="inv-dialog-content inv-max-w-2xl">
                            <h3 className="inv-dialog-title inv-mb-4">Create Transfer</h3>
                            <TransferCreateForm tenantSlug={tenantSlug} onSuccess={() => setIsCreateOpen(false)} onCancel={() => setIsCreateOpen(false)} />
                        </div>
                    </div>
                )}

                <TransferApproveDialog tenantSlug={tenantSlug} transfer={approveTarget} onClose={() => setApproveTarget(null)} onSuccess={() => setApproveTarget(null)} />
                <TransferCompleteDialog tenantSlug={tenantSlug} transfer={completeTarget} onClose={() => setCompleteTarget(null)} onSuccess={() => setCompleteTarget(null)} />
                <TransferCancelDialog tenantSlug={tenantSlug} transfer={cancelTarget} onClose={() => setCancelTarget(null)} onSuccess={() => setCancelTarget(null)} />
            </div>
        </InventoryScopeGuard>
    );
};

export default TransfersPage;