// frontend/src/components/reporting/detail/SupplierLifecycleTable.tsx

import ReportEmptyState from "../common/ReportEmptyState";
import ReportSkeleton from "../common/ReportSkeleton";
import { formatDateTime } from "@/utils/reporting";

export interface SupplierLifecycleTableProps {
    rows: Array<Record<string, unknown>>;
    loading?: boolean;
    className?: string;
}

const SupplierLifecycleTable = ({ rows, loading = false, className = "" }: SupplierLifecycleTableProps) => {
    if (loading) return <ReportSkeleton variant="table" lines={5} className={className} />;
    if (!rows || rows.length === 0) return <ReportEmptyState title="No lifecycle events" description="No supplier lifecycle events found." className={className} />;
    return (
        <div className={`rpt-table-wrap ${className}`.trim()}>
            <table className="rpt-table">
                <thead>
                    <tr>
                        <th>Action</th>
                        <th>Target</th>
                        <th>Date</th>
                    </tr>
                </thead>
                <tbody>
                    {rows.map((row, index) => (
                        <tr key={String(row["id"] ?? index)} className="rpt-table__row">
                            <td>{String(row["action"] ?? "—")}</td>
                            <td>{String(row["target_id"] ?? "—")}</td>
                            <td>{formatDateTime(String(row["created_at"] ?? ""))}</td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default SupplierLifecycleTable;