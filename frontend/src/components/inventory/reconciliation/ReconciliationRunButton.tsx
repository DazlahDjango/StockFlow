import { type FC } from "react";
import { useReconciliation } from "@/hooks/inventory";
import { RefreshCw } from "lucide-react";

interface ReconciliationRunButtonProps {
    tenantSlug: string;
}

export const ReconciliationRunButton: FC<ReconciliationRunButtonProps> = ({ tenantSlug }) => {
    const { run, loading } = useReconciliation(tenantSlug, false);

    const handleRun = async () => {
        try {
            await run();
        } catch {
            // Error handled by store
        }
    };

    return (
        <button
            type="button"
            className="inv-btn inv-btn-primary inv-flex inv-items-center inv-gap-2"
            onClick={handleRun}
            disabled={loading}
        >
            <RefreshCw size={16} className={loading ? "inv-spin" : ""} />
            {loading ? "Running..." : "Run Reconciliation"}
        </button>
    );
};

export default ReconciliationRunButton;