// frontend/src/components/reporting/detail/MovementHistoryTable.tsx

import MovementHistoryRow from "./MovementHistoryRow";
import ReportEmptyState from "../common/ReportEmptyState";
import ReportSkeleton from "../common/ReportSkeleton";
import type { MovementHistoryRow as MovementHistoryRowType } from "@/types/reporting";

export interface MovementHistoryTableProps {
    rows: MovementHistoryRowType[];
    loading?: boolean;
    emptyMessage?: string;
    onRowClick?: (row: MovementHistoryRowType) => void;
    className?: string;
}

const MovementHistoryTable = ({ rows, loading = false, emptyMessage = "No stock movements found.", onRowClick, className = "" }: MovementHistoryTableProps) => {
    if (loading) return <ReportSkeleton variant="table" lines={8} className={className} />;
    if (!rows || rows.length === 0) return <ReportEmptyState title="No movements" description={emptyMessage} className={className} />;
    return (
        <div className={`rpt-table-wrap ${className}`.trim()}>
            <table className="rpt-table">
                <thead>
                    <tr>
                        <th aria-label="Direction" />
                        <th>Type</th>
                        <th>Product</th>
                        <th>Warehouse</th>
                        <th className="rpt-table__num">Quantity</th>
                        <th>Reference</th>
                        <th>Date</th>
                    </tr>
                </thead>
                <tbody>
                    {rows.map((row) => (
                        <MovementHistoryRow key={row.id} row={row} onClick={onRowClick ? () => onRowClick(row) : undefined} />
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default MovementHistoryTable;