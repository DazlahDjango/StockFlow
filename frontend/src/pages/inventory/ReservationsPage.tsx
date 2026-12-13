import { type FC, useState } from "react";
import { useTenantSlug } from "@/hooks/tenants";
import { useReservations } from "@/hooks/inventory";
import { useInventoryContext } from "@/contexts/inventory";
import { ReservationList, ReservationFilters, ReservationCreateForm, ReservationReleaseDialog, ReservationExpireDialog } from "@/components/inventory/reservations";
import { InventoryPagination, InventoryScopeGuard } from "@/components/inventory/common";
import type { StockReservation } from "@/types/inventory";
import { Plus, LayoutGrid, List } from "lucide-react";

export const ReservationsPage: FC = () => {
    const tenantSlug = useTenantSlug() ?? "";
    const { viewMode, setViewMode } = useInventoryContext();
    const { reservations, loading, meta, load } = useReservations(tenantSlug);

    const [search, setSearch] = useState("");
    const [statusFilter, setStatusFilter] = useState("");

    const [isCreateOpen, setIsCreateOpen] = useState(false);
    const [releaseTarget, setReleaseTarget] = useState<StockReservation | null>(null);
    const [expireTarget, setExpireTarget] = useState<StockReservation | null>(null);

    const filteredReservations = reservations.filter(r => {
        if (search && !r.reference_id.toLowerCase().includes(search.toLowerCase())) return false;
        if (statusFilter && r.status !== statusFilter) return false;
        return true;
    });

    return (
        <InventoryScopeGuard>
            <div className="inv-page-container inv-flex inv-flex-col inv-gap-6">
                <div className="inv-flex inv-justify-between inv-items-center">
                    <div>
                        <h1 className="inv-heading-1">Stock Reservations</h1>
                        <p className="inv-text-secondary inv-mt-1">Manage holds on inventory for sales orders and other demand.</p>
                    </div>
                    <div className="inv-flex inv-gap-2">
                        <button className="inv-btn inv-btn-secondary" onClick={() => setViewMode(viewMode === "table" ? "card" : "table")}>
                            {viewMode === "table" ? <LayoutGrid size={16} /> : <List size={16} />}
                        </button>
                        <button className="inv-btn inv-btn-primary" onClick={() => setIsCreateOpen(true)}>
                            <Plus size={16} /> New Reservation
                        </button>
                    </div>
                </div>

                <ReservationFilters search={search} onSearchChange={setSearch} statusFilter={statusFilter} onStatusChange={setStatusFilter} />

                <ReservationList reservations={filteredReservations} viewMode={viewMode} loading={loading} />

                <InventoryPagination
                    page={meta.page} totalPages={meta.totalPages} totalCount={meta.totalCount}
                    hasNext={meta.next !== null} hasPrevious={meta.previous !== null}
                    onPageChange={(_p) => load()}
                />

                {isCreateOpen && (
                    <div className="inv-dialog-overlay">
                        <div className="inv-dialog-content">
                            <h3 className="inv-dialog-title inv-mb-4">Create Reservation</h3>
                            <ReservationCreateForm tenantSlug={tenantSlug} onSuccess={() => setIsCreateOpen(false)} onCancel={() => setIsCreateOpen(false)} />
                        </div>
                    </div>
                )}

                <ReservationReleaseDialog tenantSlug={tenantSlug} reservation={releaseTarget} onClose={() => setReleaseTarget(null)} onSuccess={() => setReleaseTarget(null)} />
                <ReservationExpireDialog tenantSlug={tenantSlug} reservation={expireTarget} onClose={() => setExpireTarget(null)} onSuccess={() => setExpireTarget(null)} />
            </div>
        </InventoryScopeGuard>
    );
};

export default ReservationsPage;