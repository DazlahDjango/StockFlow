// frontend/src/components/sales/dispatches/DispatchDetail.tsx

import { SalesPageHeader, SalesStatusTag, QuantityText } from "../common";
import { DispatchTrackingPanel } from "./DispatchTrackingPanel";
import { describeDispatchStatus } from "@/utils/sales";
import type { Dispatch } from "@/types/sales";

interface DispatchDetailProps {
    dispatch: Dispatch;
    onBack: () => void;
    onRefresh: () => void;
}

export const DispatchDetail = ({ dispatch, onBack, onRefresh }: DispatchDetailProps) => {
    return (
        <div className="sls-dispatch-detail">
            <SalesPageHeader
                title={dispatch.dispatch_number}
                description={`Order: ${dispatch.order_id}`}
                breadcrumbs={<button onClick={onBack} className="sls-btn-text">← Back to Dispatches</button>}
            />

            <div className="sls-grid sls-grid-cols-2 sls-mt-6">
                <div className="sls-card">
                    <h3 className="sls-card-title">Dispatch Information</h3>
                    <div className="sls-detail-list">
                        <div className="sls-detail-row">
                            <span className="sls-detail-label">Status</span>
                            <SalesStatusTag descriptor={describeDispatchStatus(dispatch.status)} />
                        </div>
                        <div className="sls-detail-row">
                            <span className="sls-detail-label">Carrier</span>
                            <span>{dispatch.carrier || "—"}</span>
                        </div>
                        <div className="sls-detail-row">
                            <span className="sls-detail-label">Tracking Number</span>
                            <span>{dispatch.tracking_number || "—"}</span>
                        </div>
                        <div className="sls-detail-row">
                            <span className="sls-detail-label">Quantity Dispatched</span>
                            <QuantityText value={dispatch.quantity_dispatched} variant="positive" className="sls-font-bold" />
                        </div>
                    </div>
                </div>

                <DispatchTrackingPanel dispatch={dispatch} onRefresh={onRefresh} />
            </div>
        </div>
    );
};

export default DispatchDetail;