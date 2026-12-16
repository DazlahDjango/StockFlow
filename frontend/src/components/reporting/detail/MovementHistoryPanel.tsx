// frontend/src/components/reporting/detail/MovementHistoryPanel.tsx

import { useCallback, useEffect } from "react";
import ReportPanel from "../common/ReportPanel";
import MovementHistoryTable from "./MovementHistoryTable";
import MovementHistoryFilters from "./MovementHistoryFilters";
import MovementHistorySummaryCards from "./MovementHistorySummaryCards";
import ReportScopeBar from "../common/ReportScopeBar";
import ExportButton from "../common/ExportButton";
import { useDetailReports } from "@/hooks/reporting/useDetailReports";
import type { MovementHistoryRow } from "@/types/reporting";
import type { Warehouse } from "@/types/warehouse";

export interface MovementHistoryPanelProps {
    slug: string;
    warehouses?: Warehouse[];
    movementTypes?: string[];
    referenceTypes?: string[];
    onRowClick?: (row: MovementHistoryRow) => void;
    className?: string;
}

const MovementHistoryPanel = ({ slug, warehouses = [], movementTypes = [], referenceTypes = [], onRowClick, className = "" }: MovementHistoryPanelProps) => {
    const { movements, movementsLoading, movementsError, movementsSummary, movementsSummaryLoading, loadMovements, loadMovementsSummary } = useDetailReports();

    const load = useCallback((filters?: Record<string, unknown>) => {
        loadMovements(slug, filters as never);
        loadMovementsSummary(slug, { days: 30 });
    }, [loadMovements, loadMovementsSummary, slug]);

    useEffect(() => { load(); }, [load]);

    return (
        <div className={`rpt-movement-history-panel ${className}`.trim()}>
            <ReportScopeBar warehouses={warehouses} />
            <MovementHistorySummaryCards summary={movementsSummary as Record<string, unknown> | null} loading={movementsSummaryLoading} />
            <ReportPanel
                title="Stock movements"
                subtitle="Stock in, stock out and neutral movements"
                actions={<ExportButton slug={slug} reportKey="inventory.movements.list" />}
                loading={movementsLoading}
                error={movementsError}
                onRetry={() => load()}
                empty={movements.length === 0 && !movementsLoading}
                emptyMessage="No stock movements match the current filters."
            >
                <MovementHistoryFilters
                    movementTypes={movementTypes}
                    referenceTypes={referenceTypes}
                    onApply={(filters) => load(filters)}
                />
                <MovementHistoryTable rows={movements} loading={movementsLoading} onRowClick={onRowClick} />
            </ReportPanel>
        </div>
    );
};

export default MovementHistoryPanel;