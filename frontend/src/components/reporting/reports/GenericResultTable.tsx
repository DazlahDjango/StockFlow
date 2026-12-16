// frontend/src/components/reporting/reports/GenericResultTable.tsx

import { useMemo } from "react";
import ReportEmptyState from "../common/ReportEmptyState";
import { formatNumber } from "@/utils/reporting";

export interface GenericResultTableProps {
    rows: Array<Record<string, unknown>>;
    columns?: string[];
    maxRows?: number;
    className?: string;
}

const isNumericValue = (value: unknown): boolean => typeof value === "number" || (typeof value === "string" && /^-?\d+(\.\d+)?$/.test(value));

const GenericResultTable = ({ rows, columns, maxRows = 200, className = "" }: GenericResultTableProps) => {
    const resolvedColumns = useMemo(() => {
        if (columns && columns.length > 0) return columns;
        const seen: string[] = [];
        for (const row of rows) {
            if (row && typeof row === "object") {
                for (const key of Object.keys(row)) {
                    if (!seen.includes(key)) seen.push(key);
                }
            }
        }
        return seen;
    }, [rows, columns]);

    if (!rows || rows.length === 0) {
        return <ReportEmptyState title="No results" description="This report returned no rows." className={className} />;
    }

    const limitedRows = rows.slice(0, maxRows);
    const hasMore = rows.length > maxRows;

    return (
        <div className={`rpt-generic-table ${className}`.trim()}>
            <div className="rpt-table-wrap">
                <table className="rpt-table">
                    <thead>
                        <tr>
                            {resolvedColumns.map((col) => (
                                <th key={col}>{col}</th>
                            ))}
                        </tr>
                    </thead>
                    <tbody>
                        {limitedRows.map((row, index) => (
                            <tr key={index} className="rpt-table__row">
                                {resolvedColumns.map((col) => {
                                    const value = row?.[col];
                                    const numeric = isNumericValue(value);
                                    return (
                                        <td key={col} className={numeric ? "rpt-table__num" : ""}>
                                            {value === null || value === undefined ? "—" : numeric ? formatNumber(value as number | string) : String(value)}
                                        </td>
                                    );
                                })}
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
            {hasMore && <p className="rpt-generic-table__note">Showing {maxRows} of {rows.length} rows. Export for the full dataset.</p>}
        </div>
    );
};

export default GenericResultTable;