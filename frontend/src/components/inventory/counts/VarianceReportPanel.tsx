import { type FC } from "react";
import type { VarianceReport } from "@/types/inventory";
import QuantityDisplay from "../common/QuantityDisplay";

interface VarianceReportPanelProps {
    report: VarianceReport;
    loading?: boolean;
}

export const VarianceReportPanel: FC<VarianceReportPanelProps> = ({ report, loading }) => {
    if (loading) return <div className="inv-p-4 inv-text-muted">Calculating variance...</div>;
    if (!report) return null;

    return (
        <div className="inv-card">
            <div className="inv-card-header">
                <h3 className="inv-card-title">Variance Report</h3>
                <p className="inv-text-sm inv-text-muted">Overview of discrepancies found during the count.</p>
            </div>
            <div className="inv-card-body inv-mt-4">
                <div className="inv-grid-2 inv-gap-4 inv-mb-6">
                    <div className="inv-bg-surface-elevated inv-p-4 inv-rounded-md inv-text-center">
                        <div className="inv-text-xs inv-text-muted inv-mb-1">Total Positive Variance</div>
                        <div className="inv-heading-3 inv-text-success">+{report.total_positive}</div>
                    </div>
                    <div className="inv-bg-surface-elevated inv-p-4 inv-rounded-md inv-text-center">
                        <div className="inv-text-xs inv-text-muted inv-mb-1">Total Negative Variance</div>
                        <div className="inv-heading-3 inv-text-danger">{report.total_negative}</div>
                    </div>
                </div>

                <div className="inv-table-container">
                    <table className="inv-table">
                        <thead>
                            <tr>
                                <th>Product ID</th>
                                <th className="inv-text-right">Book Qty</th>
                                <th className="inv-text-right">Counted Qty</th>
                                <th className="inv-text-right">Variance</th>
                            </tr>
                        </thead>
                        <tbody>
                            {report.entries.map((entry) => (
                                <tr key={entry.product_id}>
                                    <td className="inv-font-mono">{entry.product_id}</td>
                                    <td className="inv-text-right"><QuantityDisplay quantity={entry.book_quantity} /></td>
                                    <td className="inv-text-right"><QuantityDisplay quantity={entry.counted_quantity} /></td>
                                    <td className="inv-text-right inv-font-medium">
                                        <span className={
                                            Number(entry.variance) > 0 ? "inv-text-success" :
                                                Number(entry.variance) < 0 ? "inv-text-danger" : "inv-text-muted"
                                        }>
                                            {Number(entry.variance) > 0 ? "+" : ""}{entry.variance}
                                        </span>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    );
};

export default VarianceReportPanel;