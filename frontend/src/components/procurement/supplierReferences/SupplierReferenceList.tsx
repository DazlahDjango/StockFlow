import { useCallback, useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Plus, RefreshCw } from "lucide-react";
import { useSupplierOrderReferences, useProcurementScope } from "@/hooks/procurement";
import { useProcurementContext } from "@/contexts/procurement";
import type { SupplierOrderReferenceFilters as SupplierOrderReferenceFiltersType } from "@/types/procurement";
import { ProcurementEmptyState } from "@/components/procurement/common";
import SupplierReferenceFilters from "./SupplierReferenceFilters";
import SupplierReferenceTable from "./SupplierReferenceTable";
import SupplierReferenceCard from "./SupplierReferenceCard";

interface SupplierReferenceListProps {
    onCreate?: () => void;
}

export const SupplierReferenceList = ({ onCreate }: SupplierReferenceListProps) => {
    const navigate = useNavigate();
    const { tenantSlug, viewMode } = useProcurementContext();
    const { isReady } = useProcurementScope(tenantSlug);
    const { items, loading, error, fetchList, isEmpty, resetList } = useSupplierOrderReferences();
    const [filters, setFilters] = useState<SupplierOrderReferenceFiltersType>({});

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
        navigate(`/t/${tenantSlug}/procurement/supplier-references/${id}`);
    }, [navigate, tenantSlug]);

    const content = useMemo(() => {
        if (!isReady) {
            return null;
        }
        if (loading && items.length === 0) {
            return <div className="proc-list__loading">Loading supplier references...</div>;
        }
        if (error) {
            return <div className="proc-list__error">{error.message}</div>;
        }
        if (isEmpty) {
            return (
                <ProcurementEmptyState
                    title="No supplier references"
                    description="Attach supplier-facing references to purchase orders."
                    action={<button type="button" className="proc-btn proc-btn--primary" onClick={onCreate}><Plus size={14} /> New reference</button>}
                />
            );
        }
        if (viewMode === "card") {
            return (
                <div className="proc-card-grid">
                    {items.map((item) => <SupplierReferenceCard key={item.id} item={item} onSelect={handleSelect} />)}
                </div>
            );
        }
        return <SupplierReferenceTable items={items} onSelect={handleSelect} />;
    }, [isReady, loading, items, error, isEmpty, viewMode, handleSelect, onCreate]);

    return (
        <section className="proc-list">
            <header className="proc-list__header">
                <h2 className="proc-list__title">Supplier references</h2>
                <div className="proc-list__actions">
                    <button type="button" className="proc-btn proc-btn--ghost" onClick={load} disabled={loading}>
                        <RefreshCw size={14} /> Refresh
                    </button>
                    <button type="button" className="proc-btn proc-btn--primary" onClick={onCreate}>
                        <Plus size={14} /> New reference
                    </button>
                </div>
            </header>
            <SupplierReferenceFilters value={filters} onChange={setFilters} onReset={() => setFilters({})} />
            {content}
        </section>
    );
};

export default SupplierReferenceList;