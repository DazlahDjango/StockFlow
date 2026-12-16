// frontend/src/components/reporting/detail/SupplierPerformanceTable.tsx

import ReportEmptyState from "../common/ReportEmptyState";
import ReportSkeleton from "../common/ReportSkeleton";

export interface SupplierPerformanceTableProps {
    rows: Array<Record<string, unknown>>;
    loading?: boolean;
    className?: string;
}

const SupplierPerformanceTable = ({ rows, loading = false, className = "" }: SupplierPerformanceTableProps) => {
    if (loading) return <ReportSkeleton variant="table" lines={5} className={className} />;
    if (!rows || rows.length === 0) return <ReportEmptyState title="No performance data" description="No supplier performance data available." className={className} />;
    return (
        <div className={`rpt-table-wrap ${className}`.trim()}>
            <table className="rpt-table">
                <thead>
                    <tr>
                        <th>Supplier</th>
                        <th className="rpt-table__num">Orders</th>
                        <th className="rpt-table__num">Fulfillment rate</th>
                        <th className="rpt-table__num">Rejection rate</th>
                        <th className="rpt-table__num">Total value</th>
                    </tr>
                </thead>
                <tbody>
                    {rows.map((row, index) => (
                        <tr key={String(row["supplier_id"] ?? index)} className="rpt-table__row">
                            <td>{String(row["supplier_name"] ?? `Supplier ${row["supplier_id"] ?? ""}`)}</td>
                            <td className="rpt-table__num">{String(row["orders"] ?? 0)}</td>
                            <td className="rpt-table__num">{String(row["fulfillment_rate_pct"] ?? 0)}%</td>
                            <td className="rpt-table__num">{String(row["rejection_rate_pct"] ?? 0)}%</td>
                            <td className="rpt-table__num">{String(row["total_value"] ?? "0")}</td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default SupplierPerformanceTable;