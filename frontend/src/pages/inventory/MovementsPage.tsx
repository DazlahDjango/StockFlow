import { type FC, useState } from "react";
import { useTenantSlug } from "@/hooks/tenants";
import { useMovements } from "@/hooks/inventory";
import { useInventoryContext } from "@/contexts/inventory";
import { MovementList, MovementFilters, MovementCreateForm } from "@/components/inventory/movements";
import { InventoryPagination, InventoryScopeGuard } from "@/components/inventory/common";
import { Plus, LayoutGrid, List } from "lucide-react";

export const MovementsPage: FC = () => {
    const tenantSlug = useTenantSlug() ?? "";
    const { viewMode, setViewMode } = useInventoryContext();
    const { movements, loading, meta, load } = useMovements(tenantSlug);

    const [search, setSearch] = useState("");
    const [typeFilter, setTypeFilter] = useState("");
    const [directionFilter, setDirectionFilter] = useState("");
    const [isCreateOpen, setIsCreateOpen] = useState(false);

    const filteredMovements = movements.filter(m => {
        if (search && !m.reference_id.toLowerCase().includes(search.toLowerCase())) return false;
        if (typeFilter && m.movement_type !== typeFilter) return false;
        if (directionFilter && m.direction !== directionFilter) return false;
        return true;
    });

    return (
        <InventoryScopeGuard>
            <div className="inv-page-container inv-flex inv-flex-col inv-gap-6">
                <div className="inv-flex inv-justify-between inv-items-center">
                    <div>
                        <h1 className="inv-heading-1">Stock Movements</h1>
                        <p className="inv-text-secondary inv-mt-1">Immutable ledger of all inventory transactions.</p>
                    </div>
                    <div className="inv-flex inv-gap-2">
                        <button className="inv-btn inv-btn-secondary" onClick={() => setViewMode(viewMode === "table" ? "card" : "table")}>
                            {viewMode === "table" ? <LayoutGrid size={16} /> : <List size={16} />}
                        </button>
                        <button className="inv-btn inv-btn-primary" onClick={() => setIsCreateOpen(true)}>
                            <Plus size={16} /> Record Movement
                        </button>
                    </div>
                </div>

                <MovementFilters
                    search={search} onSearchChange={setSearch}
                    typeFilter={typeFilter} onTypeChange={setTypeFilter}
                    directionFilter={directionFilter} onDirectionChange={setDirectionFilter}
                />

                <MovementList movements={filteredMovements} viewMode={viewMode} loading={loading} />

                <InventoryPagination
                    page={meta.page} totalPages={meta.totalPages} totalCount={meta.totalCount}
                    hasNext={meta.next !== null} hasPrevious={meta.previous !== null}
                    onPageChange={(_p) => load()}
                />

                {isCreateOpen && (
                    <div className="inv-dialog-overlay">
                        <div className="inv-dialog-content inv-max-w-lg">
                            <h3 className="inv-dialog-title inv-mb-4">Record Movement</h3>
                            <MovementCreateForm tenantSlug={tenantSlug} onSuccess={() => setIsCreateOpen(false)} onCancel={() => setIsCreateOpen(false)} />
                        </div>
                    </div>
                )}
            </div>
        </InventoryScopeGuard>
    );
};

export default MovementsPage;