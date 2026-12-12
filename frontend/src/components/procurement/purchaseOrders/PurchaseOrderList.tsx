import { useCallback, useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Plus, RefreshCw } from "lucide-react";
import { usePurchaseOrders, useProcurementScope } from "@/hooks/procurement";
import { useProcurementContext } from "@/contexts/procurement";
import type { PurchaseOrderFilters as PurchaseOrderFiltersType } from "@/types/procurement";
import { ProcurementEmptyState } from "@/components/procurement/common";
import PurchaseOrderFilters from "./PurchaseOrderFilters";
import PurchaseOrderTable from "./PurchaseOrderTable";
import PurchaseOrderCard from "./PurchaseOrderCard";

interface PurchaseOrderListProps {
    onCreate?: () => void;
}

export const PurchaseOrderList = ({ onCreate }: PurchaseOrderListProps) => {
    const navigate = useNavigate();
    const { tenantSlug, viewMode, activeWarehouseId } = useProcurementContext();
    const { isReady } = useProcurementScope(tenantSlug);
    const { items, loading, error, fetchList, isEmpty, resetList } = usePurchaseOrders();
    const [filters, setFilters] = useState<PurchaseOrderFiltersType>({});

    const load = useCallback(() => {
        if (!tenantSlug) {
            return;
        }
        const composed: PurchaseOrderFiltersType = { ...filters };
        if (activeWarehouseId) {
            composed.destination_warehouse = activeWarehouseId;
        }
        fetchList(tenantSlug, composed).catch(() => undefined);
    }, [tenantSlug, filters, activeWarehouseId, fetchList]);

    useEffect(() => {
        load();
        return () => {
            resetList();
        };
    }, [load, resetList]);

    const handleSelect = useCallback((id: string) => {
        navigate(`/t/${tenantSlug}/procurement/orders/${id}`);
    }, [navigate, tenantSlug]);

    const content = useMemo(() => {
        if (!isReady) {
            return null;
        }
        if (loading && items.length === 0) {
            return <div className="proc-list__loading">Loading purchase orders...</div>;
        }
        if (error) {
            return <div className="proc-list__error">{error.message}</div>;
        }
        if (isEmpty) {
            return (
                <ProcurementEmptyState
                    title="No purchase orders yet"
                    description="Create your first order to start receiving goods."
                    action={<button type="button" className="proc-btn proc-btn--primary" onClick={onCreate}><Plus size={14} /> New order</button>}
                />
            );
        }
        if (viewMode === "card") {
            return (
                <div className="proc-card-grid">
                    {items.map((item) => <PurchaseOrderCard key={item.id} item={item} onSelect={handleSelect} />)}
                </div>
            );
        }
        return <PurchaseOrderTable items={items} onSelect={handleSelect} />;
    }, [isReady, loading, items, error, isEmpty, viewMode, handleSelect, onCreate]);

    return (
        <section className="proc-list">
            <header className="proc-list__header">
                <h2 className="proc-list__title">Purchase orders</h2>
                <div className="proc-list__actions">
                    <button type="button" className="proc-btn proc-btn--ghost" onClick={load} disabled={loading}>
                        <RefreshCw size={14} /> Refresh
                    </button>
                    <button type="button" className="proc-btn proc-btn--primary" onClick={onCreate}>
                        <Plus size={14} /> New order
                    </button>
                </div>
            </header>
            <PurchaseOrderFilters value={filters} onChange={setFilters} onReset={() => setFilters({})} />
            {content}
        </section>
    );
};

export default PurchaseOrderList;