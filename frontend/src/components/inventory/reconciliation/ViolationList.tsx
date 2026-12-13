import { type FC } from "react";
import type { InvariantViolation } from "@/types/inventory";
import { AlertTriangle, ArrowRight } from "lucide-react";

interface ViolationListProps {
    violations: InvariantViolation[];
}

export const ViolationList: FC<ViolationListProps> = ({ violations }) => {
    if (!violations || violations.length === 0) {
        return <div className="inv-text-muted">No violations found. The ledger is in perfect sync with the balances.</div>;
    }

    return (
        <div className="inv-flex inv-flex-col inv-gap-3">
            {violations.map((violation, idx) => (
                <div key={`${violation.balance_id}-${idx}`} className="inv-card inv-border-danger inv-flex inv-items-start inv-gap-4">
                    <div className="inv-mt-1 inv-text-danger">
                        <AlertTriangle size={20} />
                    </div>
                    <div className="inv-flex-1">
                        <div className="inv-flex inv-items-center inv-gap-2">
                            <span className="inv-font-medium inv-text-danger">{violation.code.replace(/_/g, " ").toUpperCase()}</span>
                            <span className="inv-badge inv-badge-danger">Violation</span>
                        </div>
                        <div className="inv-text-sm inv-text-secondary inv-mt-2">
                            Balance <span className="inv-font-mono inv-text-primary">{violation.balance_id}</span> (Product: {violation.product_id}, Warehouse: {violation.warehouse_id})
                        </div>
                        <div className="inv-flex inv-items-center inv-gap-2 inv-mt-2 inv-text-sm">
                            <span className="inv-text-muted">Expected:</span>
                            <span className="inv-font-mono inv-text-success">{violation.expected}</span>
                            <ArrowRight size={14} className="inv-text-muted" />
                            <span className="inv-text-muted">Actual:</span>
                            <span className="inv-font-mono inv-text-danger">{violation.actual}</span>
                        </div>
                        {violation.details && Object.keys(violation.details).length > 0 && (
                            <div className="inv-mt-2 inv-bg-surface-elevated inv-p-2 inv-rounded-md inv-text-xs inv-font-mono inv-text-muted">
                                {JSON.stringify(violation.details)}
                            </div>
                        )}
                    </div>
                </div>
            ))}
        </div>
    );
};

export default ViolationList;