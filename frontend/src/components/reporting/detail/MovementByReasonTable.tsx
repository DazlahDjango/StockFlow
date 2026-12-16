// frontend/src/components/reporting/detail/MovementByReasonTable.tsx

import ReportEmptyState from "../common/ReportEmptyState";
import ReportSkeleton from "../common/ReportSkeleton";
import { formatNumber, formatQuantity } from "@/utils/reporting";

export interface MovementByReasonTableProps {
    rows: Array<Record<string, unknown>>;
    loading?: boolean;
    className?: string;
}

const toNumber = (value: unknown): number => {
    if (typeof value === "number") return value;
    if (typeof value === "string") {
        const parsed = Number(value);
        return Number.isFinite(parsed) ? parsed : 0;
    }
    return 0;
};

const MovementByReasonTable = ({ rows, loading = false, className = "" }: MovementByReasonTableProps) => {
    if (loading) return <ReportSkeleton variant="table" lines={5} className={className} />;
    if (!rows || rows.length === 0) return <ReportEmptyState title="No reasons" description="No movement reasons found for this period." className={className} />;
    return (
        <div className={`rpt-table-wrap ${className}`.trim()}>
            <table className="rpt-table">
                <thead>
                    <tr>
                        <th>Reason</th>
                        <th>Code</th>
                        <th className="rpt-table__num">Count</th>
                        <th className="rpt-table__num">Total quantity</th>
                    </tr>
                </thead>
                <tbody>
                    {rows.map((row, index) => (
                        <tr key={String(row["reason_id"] ?? index)} className="rpt-table__row">
                            <td>{String(row["reason__label"] ?? "Unknown")}</td>
                            <td>{String(row["reason__code"] ?? "—")}</td>
                            <td className="rpt-table__num">{formatNumber(toNumber(row["count"]))}</td>
                            <td className="rpt-table__num">{formatQuantity(toNumber(row["total_quantity"]))}</td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default MovementByReasonTable;