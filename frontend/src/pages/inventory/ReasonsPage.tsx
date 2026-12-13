import { type FC, useState } from "react";
import { useTenantSlug } from "@/hooks/tenants";
import { useReasons } from "@/hooks/inventory";
import { useInventoryContext } from "@/contexts/inventory";
import { ReasonList, ReasonFilters, ReasonCreateForm, ReasonEditForm, ReasonDeleteDialog, ReasonToggleDialog } from "@/components/inventory/reasons";
import { InventoryPagination, InventoryConfirmDialog, InventoryScopeGuard } from "@/components/inventory/common";
import type { StockMovementReason } from "@/types/inventory";
import { Plus, LayoutGrid, List } from "lucide-react";

export const ReasonsPage: FC = () => {
    const tenantSlug = useTenantSlug() ?? "";
    const { viewMode, setViewMode } = useInventoryContext();
    const { reasons, loading, meta, load } = useReasons(tenantSlug);

    const [search, setSearch] = useState("");
    const [typeFilter, setTypeFilter] = useState("");
    const [activeFilter, setActiveFilter] = useState("");

    const [isCreateOpen, setIsCreateOpen] = useState(false);
    const [editTarget, setEditTarget] = useState<StockMovementReason | null>(null);
    const [deleteTarget, setDeleteTarget] = useState<StockMovementReason | null>(null);
    const [toggleTarget, setToggleTarget] = useState<StockMovementReason | null>(null);

    const filteredReasons = reasons.filter(r => {
        if (search && !r.label.toLowerCase().includes(search.toLowerCase()) && !r.code.toLowerCase().includes(search.toLowerCase())) return false;
        if (typeFilter && r.movement_type !== typeFilter) return false;
        if (activeFilter && String(r.is_active) !== activeFilter) return false;
        return true;
    });

    return (
        <InventoryScopeGuard>
            <div className="inv-page-container inv-flex inv-flex-col inv-gap-6">
                <div className="inv-flex inv-justify-between inv-items-center">
                    <div>
                        <h1 className="inv-heading-1">Movement Reasons</h1>
                        <p className="inv-text-secondary inv-mt-1">Manage customizable reasons for stock adjustments, transfers, and counts.</p>
                    </div>
                    <div className="inv-flex inv-gap-2">
                        <button className="inv-btn inv-btn-secondary" onClick={() => setViewMode(viewMode === "table" ? "card" : "table")}>
                            {viewMode === "table" ? <LayoutGrid size={16} /> : <List size={16} />}
                        </button>
                        <button className="inv-btn inv-btn-primary" onClick={() => setIsCreateOpen(true)}>
                            <Plus size={16} /> Add Reason
                        </button>
                    </div>
                </div>

                <ReasonFilters
                    search={search} onSearchChange={setSearch}
                    typeFilter={typeFilter} onTypeChange={setTypeFilter}
                    activeFilter={activeFilter} onActiveChange={setActiveFilter}
                />

                <ReasonList
                    reasons={filteredReasons}
                    viewMode={viewMode}
                    loading={loading}
                    onEdit={setEditTarget}
                    onDelete={setDeleteTarget}
                    onToggle={setToggleTarget}
                />

                <InventoryPagination
                    page={meta.page} totalPages={meta.totalPages} totalCount={meta.totalCount}
                    hasNext={meta.next !== null} hasPrevious={meta.previous !== null}
                    onPageChange={(p) => load()} // Simplification for now
                />

                {isCreateOpen && (
                    <div className="inv-dialog-overlay">
                        <div className="inv-dialog-content">
                            <h3 className="inv-dialog-title inv-mb-4">Create Reason</h3>
                            <ReasonCreateForm tenantSlug={tenantSlug} onSuccess={() => setIsCreateOpen(false)} onCancel={() => setIsCreateOpen(false)} />
                        </div>
                    </div>
                )}

                {editTarget && (
                    <div className="inv-dialog-overlay">
                        <div className="inv-dialog-content">
                            <h3 className="inv-dialog-title inv-mb-4">Edit Reason</h3>
                            <ReasonEditForm tenantSlug={tenantSlug} reason={editTarget} onSuccess={() => setEditTarget(null)} onCancel={() => setEditTarget(null)} />
                        </div>
                    </div>
                )}

                <ReasonDeleteDialog tenantSlug={tenantSlug} reason={deleteTarget} onClose={() => setDeleteTarget(null)} onSuccess={() => setDeleteTarget(null)} />
                <ReasonToggleDialog tenantSlug={tenantSlug} reason={toggleTarget} onClose={() => setToggleTarget(null)} onSuccess={() => setToggleTarget(null)} />
            </div>
        </InventoryScopeGuard>
    );
};

export default ReasonsPage;