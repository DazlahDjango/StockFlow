import { useCallback, useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { RefreshCw } from "lucide-react";
import { useApprovals, useProcurementScope } from "@/hooks/procurement";
import { useProcurementContext } from "@/contexts/procurement";
import type { ApprovalFilters as ApprovalFiltersType } from "@/types/procurement";
import { ProcurementEmptyState } from "@/components/procurement/common";
import ApprovalFilters from "./ApprovalFilters";
import ApprovalQueueSummary from "./ApprovalQueueSummary";
import ApprovalTable from "./ApprovalTable";
import ApprovalCard from "./ApprovalCard";

export const ApprovalList = () => {
    const navigate = useNavigate();
    const { tenantSlug, viewMode } = useProcurementContext();
    const { isReady } = useProcurementScope(tenantSlug);
    const { items, loading, error, fetchList, isEmpty, resetList, summary } = useApprovals();
    const [filters, setFilters] = useState<ApprovalFiltersType>({});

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
        navigate(`/t/${tenantSlug}/procurement/approvals/${id}`);
    }, [navigate, tenantSlug]);

    const content = useMemo(() => {
        if (!isReady) {
            return null;
        }
        if (loading && items.length === 0) {
            return <div className="proc-list__loading">Loading approvals...</div>;
        }
        if (error) {
            return <div className="proc-list__error">{error.message}</div>;
        }
        if (isEmpty) {
            return <ProcurementEmptyState title="No approvals" description="There are no approvals matching the current filters." />;
        }
        if (viewMode === "card") {
            return (
                <div className="proc-card-grid">
                    {items.map((item) => <ApprovalCard key={item.id} item={item} onSelect={handleSelect} />)}
                </div>
            );
        }
        return <ApprovalTable items={items} onSelect={handleSelect} />;
    }, [isReady, loading, items, error, isEmpty, viewMode, handleSelect]);

    return (
        <section className="proc-list">
            <header className="proc-list__header">
                <h2 className="proc-list__title">Approvals</h2>
                <div className="proc-list__actions">
                    <button type="button" className="proc-btn proc-btn--ghost" onClick={load} disabled={loading}>
                        <RefreshCw size={14} /> Refresh
                    </button>
                </div>
            </header>
            <ApprovalQueueSummary pending={summary.pending} overdue={0} decided={summary.approved + summary.rejected} />
            <ApprovalFilters value={filters} onChange={setFilters} onReset={() => setFilters({})} />
            {content}
        </section>
    );
};

export default ApprovalList;