// frontend/src/components/sales/policies/PolicySnapshotPanel.tsx

import type { SalesPolicySnapshot } from "@/types/sales";

interface PolicySnapshotPanelProps {
    snapshot: SalesPolicySnapshot | null;
}

export const PolicySnapshotPanel = ({ snapshot }: PolicySnapshotPanelProps) => {
    return (
        <div className="sls-card sls-snapshot-panel">
            <h3 className="sls-card-title">Policy Snapshot</h3>
            {!snapshot || Object.keys(snapshot).length === 0 ? (
                <p className="sls-text-muted sls-text-sm">No snapshot available.</p>
            ) : (
                <pre className="sls-code-block sls-max-h-64">{JSON.stringify(snapshot, null, 2)}</pre>
            )}
        </div>
    );
};

export default PolicySnapshotPanel;