import { type FC } from "react";
import type { BalanceExplanation } from "@/types/inventory";

interface BalanceExplanationPanelProps {
    explanation: BalanceExplanation;
    loading?: boolean;
}

export const BalanceExplanationPanel: FC<BalanceExplanationPanelProps> = ({ explanation, loading }) => {
    if (loading) return <div className="inv-text-muted">Calculating balance explanation...</div>;
    if (!explanation) return <div className="inv-text-muted">No explanation available.</div>;

    return (
        <div className="inv-card">
            <div className="inv-card-header">
                <h3 className="inv-card-title">Balance Explanation</h3>
                <p className="inv-text-sm inv-text-muted">Product: {explanation.product_id} @ Warehouse: {explanation.warehouse_id}</p>
            </div>
            <div className="inv-card-body inv-mt-4">
                <div className="inv-flex inv-items-center inv-justify-between inv-p-4 inv-bg-surface-elevated inv-rounded-md inv-mb-4">
                    <span className="inv-font-medium">Final Calculated Balance</span>
                    <span className="inv-heading-3 inv-text-primary">{explanation.final_balance}</span>
                </div>

                <div className="inv-table-container">
                    <table className="inv-table">
                        <thead>
                            <tr>
                                <th>Date</th>
                                <th>Type</th>
                                <th>Reference</th>
                                <th className="inv-text-right">Movement</th>
                                <th className="inv-text-right">Running Balance</th>
                            </tr>
                        </thead>
                        <tbody>
                            {explanation.steps.map((step, idx) => (
                                <tr key={idx}>
                                    <td className="inv-text-sm">{new Date(step.occurred_at).toLocaleDateString()}</td>
                                    <td>{step.movement_type}</td>
                                    <td className="inv-font-mono inv-text-xs">{step.reference_type}:{step.reference_id}</td>
                                    <td className="inv-text-right">
                                        <span className={step.direction === "in" ? "inv-text-success" : step.direction === "out" ? "inv-text-danger" : ""}>
                                            {step.direction === "in" ? "+" : step.direction === "out" ? "-" : ""}{step.quantity}
                                        </span>
                                    </td>
                                    <td className="inv-text-right inv-font-medium">{step.quantity}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    );
};

export default BalanceExplanationPanel;