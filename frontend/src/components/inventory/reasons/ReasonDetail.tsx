import { type FC } from "react";
import type { StockMovementReason } from "@/types/inventory";
import MovementTypeBadge from "../common/MovementTypeBadge";

interface ReasonDetailProps {
    reason: StockMovementReason;
}

export const ReasonDetail: FC<ReasonDetailProps> = ({ reason }) => {
    return (
        <div className="inv-detail-view">
            <div className="inv-detail-header">
                <div>
                    <h2 className="inv-heading-2">{reason.label}</h2>
                    <p className="inv-text-muted inv-font-mono">{reason.code}</p>
                </div>
                <div className="inv-flex inv-gap-2">
                    <MovementTypeBadge type={reason.movement_type} />
                    <span className={`inv-badge ${reason.is_active ? "inv-badge-success" : "inv-badge-neutral"}`}>
                        {reason.is_active ? "Active" : "Inactive"}
                    </span>
                    {reason.is_system && <span className="inv-badge inv-badge-primary">System</span>}
                </div>
            </div>

            <div className="inv-grid-2 inv-mt-6">
                <div className="inv-card">
                    <h4 className="inv-card-title">Metadata</h4>
                    <dl className="inv-dl inv-mt-4">
                        <div className="inv-dl-row">
                            <dt>Created At</dt>
                            <dd>{new Date(reason.created_at).toLocaleString()}</dd>
                        </div>
                        <div className="inv-dl-row">
                            <dt>Last Updated</dt>
                            <dd>{new Date(reason.updated_at).toLocaleString()}</dd>
                        </div>
                    </dl>
                </div>
            </div>
        </div>
    );
};

export default ReasonDetail;