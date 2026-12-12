import { useCallback, useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Plus, RefreshCw } from "lucide-react";
import { usePurchaseRequests, useProcurementScope } from "@/hooks/procurement";
import { useProcurementContext } from "@/contexts/procurement";
import type { PurchaseRequestFilters as PurchaseRequestFiltersType } from "@/types/procurement";
import { ProcurementEmptyState } from "@/components/procurement/common";
import PurchaseRequestFilters from "./PurchaseRequestFilters";
import PurchaseRequestTable from "./PurchaseRequestTable";
import PurchaseRequestCard from "./PurchaseRequestCard";

interface PurchaseRequestListProps {
    onCreate?: () => void;
}

export const PurchaseRequestList = ({ onCreate }: PurchaseRequestListProps) => {
    const navigate = useNavigate();
    const { tenantSlug, viewMode } = useProcurementContext();
    const { isReady } = useProcurementScope(tenantSlug);
    const { items, loading, error, fetchList, isEmpty, resetList } = usePurchaseRequests();
    const [filters, setFilters] = useState<PurchaseRequestFiltersType>({});

    const load = useCallback(() => {
        if (!tenantSlug) {
            return;
        }
        fetchList(tenantSlug, filters).catch(() => undefined);
    }, [tenantSlug, filters, fetchList]);

    useEffect(() => {
        load();
        return () => {
            resetList();
        };
    }, [load, resetList]);

    const handleSelect = useCallback((id: string) => {
        navigate(`/t/${tenantSlug}/procurement/requests/${id}`);
    }, [navigate, tenantSlug]);

    const content = useMemo(() => {
        if (!isReady) {
            return null;
        }
        if (loading && items.length === 0) {
            return <div className="proc-list__loading">Loading purchase requests...</div>;
        }
        if (error) {
            return <div className="proc-list__error">{error.message}</div>;
        }
        if (isEmpty) {
            return (
                <ProcurementEmptyState
                    title="No purchase requests yet"
                    description="Create your first request to start the procurement pipeline."
                    action={<button type="button" className="proc-btn proc-btn--primary" onClick={onCreate}><Plus size={14} /> New request</button>}
                />
            );
        }
        if (viewMode === "card") {
            return (
                <div className="proc-card-grid">
                    {items.map((item) => <PurchaseRequestCard key={item.id} item={item} onSelect={handleSelect} />)}
                </div>
            );
        }
        return <PurchaseRequestTable items={items} onSelect={handleSelect} />;
    }, [isReady, loading, items, error, isEmpty, viewMode, handleSelect, onCreate]);

    return (
        <section className="proc-list">
            <header className="proc-list__header">
                <h2 className="proc-list__title">Purchase requests</h2>
                <div className="proc-list__actions">
                    <button type="button" className="proc-btn proc-btn--ghost" onClick={load} disabled={loading}>
                        <RefreshCw size={14} /> Refresh
                    </button>
                    <button type="button" className="proc-btn proc-btn--primary" onClick={onCreate}>
                        <Plus size={14} /> New request
                    </button>
                </div>
            </header>
            <PurchaseRequestFilters value={filters} onChange={setFilters} onReset={() => setFilters({})} />
            {content}
        </section>
    );
};

export default PurchaseRequestList;