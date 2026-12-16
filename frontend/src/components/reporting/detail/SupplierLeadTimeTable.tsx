// frontend/src/components/reporting/detail/SupplierLeadTimeTable.tsx

import ReportEmptyState from "../common/ReportEmptyState";
import ReportSkeleton from "../common/ReportSkeleton";

export interface SupplierLeadTimeTableProps {
    rows: Array<Record<string, unknown>>;
    loading?: boolean;
    className?: string;
}

const SupplierLeadTimeTable = ({ rows, loading = false, className = "" }: SupplierLeadTimeTableProps) => {
    if (loading) return <ReportSkeleton variant="table" lines={5} className={className} />;
    if (!rows || rows.length === 0) return <ReportEmptyState title="No lead time data" description="No supplier lead time data available." className={className} />;
    return (
        <div className={`rpt-table-wrap ${className}`.trim()}>
            <table className="rpt-table">
                <thead>
                    <tr>
                        <th>Supplier</th>
                        <th className="rpt-table__num">Orders</th>
                        <th className="rpt-table__num">Avg lead hours</th>
                    </tr>
                </thead>
                <tbody>
                    {rows.map((row, index) => (
                        <tr key={String(row["supplier_id"] ?? index)} className="rpt-table__row">
                            <td>{String(row["supplier_name"] ?? `Supplier ${row["supplier_id"] ?? ""}`)}</td>
                            <td className="rpt-table__num">{String(row["orders"] ?? 0)}</td>
                            <td className="rpt-table__num">{String(row["avg_lead_hours"] ?? 0)}</td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
};

export default SupplierLeadTimeTable;