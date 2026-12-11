// frontend/src/pages/sales/ReservationsPage.tsx

import { useEffect, useState } from "react";
import { useSalesContext } from "@/contexts/sales";
import { useReservations } from "@/hooks/sales";
import { SalesPageHeader, SalesDrawer } from "@/components/sales/common";
import { ReservationList, ReservationFilters, ReservationCreateForm, ReservationReleaseDialog, ReservationExpiringPanel } from "@/components/sales/reservations";

export const ReservationsPage = () => {
    const { tenantSlug, orderViewMode } = useSalesContext();
    const { items, loading, fetchAll, expiring, loadExpiring } = useReservations(tenantSlug);
    const [search, setSearch] = useState("");
    const [status, setStatus] = useState("");
    const [viewMode, setViewMode] = useState<"grid" | "table">(orderViewMode);
    const [createOpen, setCreateOpen] = useState(false);
    const [releaseId, setReleaseId] = useState<string | null>(null);

    useEffect(() => {
        fetchAll({ search: search || undefined, status: status ? [status as never] : undefined }).catch(() => undefined);
        loadExpiring().catch(() => undefined);
    }, [fetchAll, loadExpiring, search, status]);

    return (
        <div className="sls-page sls-sales-root">
            <SalesPageHeader title="Reservations" description="Track and release stock reservations" actions={<button className="sls-btn sls-btn-primary" onClick={() => setCreateOpen(true)}>New Reservation</button>} />
            <ReservationFilters searchTerm={search} onSearchChange={setSearch} statusFilter={status} onStatusChange={setStatus} viewMode={viewMode} onViewModeChange={setViewMode} />
            <ReservationExpiringPanel items={expiring} isLoading={loading} onRelease={setReleaseId} />
            <ReservationList
                items={items}
                isLoading={loading}
                viewMode={viewMode}
                onView={(id) => console.log("view", id)}
                onRelease={(id) => setReleaseId(id)}
            />
            <SalesDrawer isOpen={createOpen} onClose={() => setCreateOpen(false)} title="Create Reservation">
                <ReservationCreateForm tenantSlug={tenantSlug} onSuccess={() => { setCreateOpen(false); fetchAll({}).catch(() => undefined); }} onCancel={() => setCreateOpen(false)} />
            </SalesDrawer>
            {releaseId && <ReservationReleaseDialog tenantSlug={tenantSlug} reservationId={releaseId} isOpen onClose={() => setReleaseId(null)} onSuccess={() => { setReleaseId(null); fetchAll({}).catch(() => undefined); }} />}
        </div>
    );
};

export default ReservationsPage;