// frontend/src/components/sales/policies/PolicyDetail.tsx

import { SalesPageHeader, SalesStatusTag } from "../common";
import { PolicySnapshotPanel } from "./PolicySnapshotPanel";
import type { SalesPolicy } from "@/types/sales";

interface PolicyDetailProps {
    policy: SalesPolicy;
    onBack: () => void;
    onEdit: () => void;
}

export const PolicyDetail = ({ policy, onBack, onEdit }: PolicyDetailProps) => {
    return (
        <div className="sls-policy-detail">
            <SalesPageHeader
                title={policy.key}
                description={`Group: ${policy.group || "General"}`}
                breadcrumbs={<button onClick={onBack} className="sls-btn-text">← Back to Policies</button>}
                actions={<button onClick={onEdit} className="sls-btn sls-btn-primary">Edit Policy</button>}
            />

            <div className="sls-grid sls-grid-cols-2 sls-mt-6">
                <div className="sls-card">
                    <h3 className="sls-card-title">Policy Details</h3>
                    <div className="sls-detail-list">
                        <div className="sls-detail-row">
                            <span className="sls-detail-label">Status</span>
                            <SalesStatusTag descriptor={{ label: policy.is_enabled ? "Enabled" : "Disabled", tone: policy.is_enabled ? "success" : "neutral" }} />
                        </div>
                        <div className="sls-detail-row">
                            <span className="sls-detail-label">Required</span>
                            <span>{policy.is_required ? "Yes" : "No"}</span>
                        </div>
                        <div className="sls-detail-row">
                            <span className="sls-detail-label">Overridable</span>
                            <span>{policy.is_overridable ? "Yes" : "No"}</span>
                        </div>
                        <div className="sls-detail-row">
                            <span className="sls-detail-label">Description</span>
                            <span className="sls-text-muted sls-text-sm">{policy.description || "—"}</span>
                        </div>
                        <div className="sls-detail-row">
                            <span className="sls-detail-label">Value</span>
                            <pre className="sls-code-block">{JSON.stringify(policy.value, null, 2)}</pre>
                        </div>
                    </div>
                </div>
                <PolicySnapshotPanel snapshot={null} />
            </div>
        </div>
    );
};

export default PolicyDetail;