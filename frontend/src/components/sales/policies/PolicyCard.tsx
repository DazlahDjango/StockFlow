// frontend/src/components/sales/policies/PolicyCard.tsx

import { Settings, Eye, Edit } from "lucide-react";
import { SalesStatusTag } from "../common";
import type { SalesPolicyListItem } from "@/types/sales";

interface PolicyCardProps {
    policy: SalesPolicyListItem;
    onView: (id: string) => void;
    onEdit: (id: string) => void;
}

export const PolicyCard = ({ policy, onView, onEdit }: PolicyCardProps) => {
    return (
        <div className="sls-card sls-policy-card" onClick={() => onView(policy.id)}>
            <div className="sls-card-header">
                <div className="sls-card-title-group">
                    <h3 className="sls-card-title">{policy.key}</h3>
                    <span className="sls-card-subtitle">{policy.group || "General"}</span>
                </div>
                <SalesStatusTag descriptor={{ label: policy.is_enabled ? "Enabled" : "Disabled", tone: policy.is_enabled ? "success" : "neutral" }} size="sm" />
            </div>
            <div className="sls-card-body">
                <div className="sls-card-row">
                    <Settings size={14} className="sls-icon-muted" />
                    <span>{policy.is_required ? "Required" : "Optional"} | {policy.is_overridable ? "Overridable" : "Locked"}</span>
                </div>
            </div>
            <div className="sls-card-actions" onClick={(e) => e.stopPropagation()}>
                <button className="sls-icon-btn" onClick={() => onView(policy.id)} title="View"><Eye size={16} /></button>
                <button className="sls-icon-btn" onClick={() => onEdit(policy.id)} title="Edit"><Edit size={16} /></button>
            </div>
        </div>
    );
};

export default PolicyCard;