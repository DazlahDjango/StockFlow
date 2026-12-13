import { type FC } from "react";
import { useReconciliation } from "@/hooks/inventory";
import ReconciliationRunButton from "./ReconciliationRunButton";
import ViolationList from "./ViolationList";
import { Activity, ShieldCheck, ShieldAlert } from "lucide-react";

interface ReconciliationDashboardProps {
    tenantSlug: string;
}

export const ReconciliationDashboard: FC<ReconciliationDashboardProps> = ({ tenantSlug }) => {
    const { report, loading, hasViolations, violationCount } = useReconciliation(tenantSlug, true);

    return (
        <div className="inv-reconciliation-dashboard inv-flex inv-flex-col inv-gap-6">
            <div className="inv-flex inv-justify-between inv-items-center">
                <div>
                    <h1 className="inv-heading-1">System Reconciliation</h1>
                    <p className="inv-text-secondary inv-mt-1">Validate the integrity of the stock ledger and balance projections.</p>
                </div>
                <ReconciliationRunButton tenantSlug={tenantSlug} />
            </div>

            {loading && !report && (
                <div className="inv-card inv-flex inv-items-center inv-justify-center inv-py-12 inv-text-muted">
                    <Activity className="inv-spin inv-mr-2" size={20} />
                    Running reconciliation checks...
                </div>
            )}

            {report && (
                <>
                    <div className="inv-grid-3 inv-gap-4">
                        <div className="inv-card inv-text-center">
                            <div className="inv-text-sm inv-text-secondary">Total Balances Checked</div>
                            <div className="inv-heading-2 inv-mt-2">{report.total_balances}</div>
                        </div>
                        <div className={`inv-card inv-text-center ${hasViolations ? "inv-border-warning" : "inv-border-success"}`}>
                            <div className="inv-text-sm inv-text-secondary">Status</div>
                            <div className={`inv-heading-2 inv-mt-2 inv-flex inv-items-center inv-justify-center inv-gap-2 ${hasViolations ? "inv-text-warning" : "inv-text-success"}`}>
                                {hasViolations ? <ShieldAlert size={24} /> : <ShieldCheck size={24} />}
                                {hasViolations ? "Issues Found" : "Healthy"}
                            </div>
                        </div>
                        <div className="inv-card inv-text-center">
                            <div className="inv-text-sm inv-text-secondary">Violations Detected</div>
                            <div className={`inv-heading-2 inv-mt-2 ${hasViolations ? "inv-text-danger" : "inv-text-muted"}`}>
                                {violationCount}
                            </div>
                        </div>
                    </div>

                    {hasViolations && (
                        <div className="inv-mt-4">
                            <h3 className="inv-heading-3 inv-mb-4">Detected Violations</h3>
                            <ViolationList violations={report.violations} />
                        </div>
                    )}
                </>
            )}
        </div>
    );
};

export default ReconciliationDashboard;