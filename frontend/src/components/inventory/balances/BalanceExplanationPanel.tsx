import { type FC } from "react";
import type { BalanceExplanation } from "@/types/inventory";
import { ArrowDownRight, ArrowUpRight, Minus } from "lucide-react";

interface BalanceExplanationPanelProps {
    explanation: BalanceExplanation;
    loading?: boolean;
}

export const BalanceExplanationPanel: FC<BalanceExplanationPanelProps> = ({ explanation, loading }) => {
    if (loading) return <div className="inv-p-4 inv-text-muted">Calculating ledger history...</div>;
    if (!explanation) return null;

    return (
        <div className="inv-card">
            <div className="inv-card-header">
                <h3 className="inv-card-title">Ledger Explanation</h3>
                <p className="inv-text-sm inv-text-muted">Trace of how the current balance was calculated.</p>
            </div>
            <div className="inv-card-body inv-mt-4">
                <div className="inv-flex inv-items-center inv-justify-between inv-p-4 inv-bg-surface-elevated inv-rounded-md inv-mb-6">
                    <span className="inv-font-medium">Final Balance</span>
                    <span className="inv-heading-2 inv-text-primary">{explanation.final_balance}</span>
                </div>

                <div className="inv-timeline">
                    {explanation.steps.map((step, idx) => {
                        const isIn = step.direction === "in";
                        const isOut = step.direction === "out";
                        const Icon = isIn ? ArrowDownRight : isOut ? ArrowUpRight : Minus;
                        const colorClass = isIn ? "inv-text-success" : isOut ? "inv-text-danger" : "inv-text-muted";

                        return (
                            <div key={`${step.movement_id}-${idx}`} className="inv-timeline-item">
                                <div className={`inv-timeline-marker ${colorClass}`} />
                                <div className="inv-timeline-content inv-flex inv-justify-between inv-items-center inv-w-full">
                                    <div>
                                        <div className="inv-flex inv-items-center inv-gap-2">
                                            <Icon size={16} className={colorClass} />
                                            <span className="inv-font-medium">{step.movement_type}</span>
                                            <span className="inv-text-xs inv-text-muted inv-font-mono">{step.reference_type}:{step.reference_id}</span>
                                        </div>
                                        <div className="inv-text-xs inv-text-secondary inv-mt-1">
                                            {new Date(step.occurred_at).toLocaleString()}
                                        </div>
                                    </div>
                                    <div className="inv-text-right">
                                        <div className={`inv-font-medium ${colorClass}`}>
                                            {isIn ? "+" : isOut ? "-" : ""}{step.quantity}
                                        </div>
                                        <div className="inv-text-xs inv-text-muted">Running: {step.quantity}</div>
                                    </div>
                                </div>
                            </div>
                        );
                    })}
                </div>
            </div>
        </div>
    );
};

export default BalanceExplanationPanel;