import { useCallback, useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Plus, RefreshCw } from "lucide-react";
import { useGoodsReceipts, useProcurementScope } from "@/hooks/procurement";
import { useProcurementContext } from "@/contexts/procurement";
import type { GoodsReceiptFilters as GoodsReceiptFiltersType } from "@/types/procurement";
import { ProcurementEmptyState } from "@/components/procurement/common";
import GoodsReceiptFilters from "./GoodsReceiptFilters";
import GoodsReceiptTable from "./GoodsReceiptTable";
import GoodsReceiptCard from "./GoodsReceiptCard";

interface GoodsReceiptListProps {
    onCreate?: () => void;
}

export const GoodsReceiptList = ({ onCreate }: GoodsReceiptListProps) => {
    const navigate = useNavigate();
    const { tenantSlug, viewMode, activeWarehouseId } = useProcurementContext();
    const { isReady } = useProcurementScope(tenantSlug);
    const { items, loading, error, fetchList, isEmpty, resetList } = useGoodsReceipts();
    const [filters, setFilters] = useState<GoodsReceiptFiltersType>({});

    const load = useCallback(() => {
        if (!tenantSlug) {
            return;
        }
        const composed: GoodsReceiptFiltersType = { ...filters };
        if (activeWarehouseId) {
            composed.warehouse = activeWarehouseId;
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
        navigate(`/t/${tenantSlug}/procurement/receipts/${id}`);
    }, [navigate, tenantSlug]);

    const content = useMemo(() => {
        if (!isReady) {
            return null;
        }
        if (loading && items.length === 0) {
            return <div className="proc-list__loading">Loading goods receipts...</div>;
        }
        if (error) {
            return <div className="proc-list__error">{error.message}</div>;
        }
        if (isEmpty) {
            return (
                <ProcurementEmptyState
                    title="No goods receipts yet"
                    description="Create your first receipt once a purchase order is approved."
                    action={<button type="button" className="proc-btn proc-btn--primary" onClick={onCreate}><Plus size={14} /> New receipt</button>}
                />
            );
        }
        if (viewMode === "card") {
            return (
                <div className="proc-card-grid">
                    {items.map((item) => <GoodsReceiptCard key={item.id} item={item} onSelect={handleSelect} />)}
                </div>
            );
        }
        return <GoodsReceiptTable items={items} onSelect={handleSelect} />;
    }, [isReady, loading, items, error, isEmpty, viewMode, handleSelect, onCreate]);

    return (
        <section className="proc-list">
            <header className="proc-list__header">
                <h2 className="proc-list__title">Goods receipts</h2>
                <div className="proc-list__actions">
                    <button type="button" className="proc-btn proc-btn--ghost" onClick={load} disabled={loading}>
                        <RefreshCw size={14} /> Refresh
                    </button>
                    <button type="button" className="proc-btn proc-btn--primary" onClick={onCreate}>
                        <Plus size={14} /> New receipt
                    </button>
                </div>
            </header>
            <GoodsReceiptFilters value={filters} onChange={setFilters} onReset={() => setFilters({})} />
            {content}
        </section>
    );
};

export default GoodsReceiptList;