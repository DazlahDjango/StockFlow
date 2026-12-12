import { useCallback, useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Plus, RefreshCw } from "lucide-react";
import { useSequences, useProcurementScope } from "@/hooks/procurement";
import { useProcurementContext } from "@/contexts/procurement";
import type { SequenceFilters as SequenceFiltersType } from "@/types/procurement";
import { ProcurementEmptyState } from "@/components/procurement/common";
import SequenceFilters from "./SequenceFilters";
import SequenceTable from "./SequenceTable";
import SequenceCard from "./SequenceCard";

interface SequenceListProps {
    onCreate?: () => void;
}

export const SequenceList = ({ onCreate }: SequenceListProps) => {
    const navigate = useNavigate();
    const { tenantSlug, viewMode } = useProcurementContext();
    const { isReady } = useProcurementScope(tenantSlug);
    const { items, loading, error, fetchList, isEmpty, resetList } = useSequences();
    const [filters, setFilters] = useState<SequenceFiltersType>({});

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
        navigate(`/t/${tenantSlug}/procurement/sequences/${id}`);
    }, [navigate, tenantSlug]);

    const content = useMemo(() => {
        if (!isReady) {
            return null;
        }
        if (loading && items.length === 0) {
            return <div className="proc-list__loading">Loading sequences...</div>;
        }
        if (error) {
            return <div className="proc-list__error">{error.message}</div>;
        }
        if (isEmpty) {
            return (
                <ProcurementEmptyState
                    title="No sequences configured"
                    description="Create a sequence to control reference numbering per scope."
                    action={<button type="button" className="proc-btn proc-btn--primary" onClick={onCreate}><Plus size={14} /> New sequence</button>}
                />
            );
        }
        if (viewMode === "card") {
            return (
                <div className="proc-card-grid">
                    {items.map((item) => <SequenceCard key={item.id} item={item} onSelect={handleSelect} />)}
                </div>
            );
        }
        return <SequenceTable items={items} onSelect={handleSelect} />;
    }, [isReady, loading, items, error, isEmpty, viewMode, handleSelect, onCreate]);

    return (
        <section className="proc-list">
            <header className="proc-list__header">
                <h2 className="proc-list__title">Sequences</h2>
                <div className="proc-list__actions">
                    <button type="button" className="proc-btn proc-btn--ghost" onClick={load} disabled={loading}>
                        <RefreshCw size={14} /> Refresh
                    </button>
                    <button type="button" className="proc-btn proc-btn--primary" onClick={onCreate}>
                        <Plus size={14} /> New sequence
                    </button>
                </div>
            </header>
            <SequenceFilters value={filters} onChange={setFilters} onReset={() => setFilters({})} />
            {content}
        </section>
    );
};

export default SequenceList;