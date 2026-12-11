// frontend/src/components/sales/returns/ReturnDetail.tsx

import { SalesPageHeader, SalesStatusTag, QuantityText, MoneyText } from "../common";
import { ReturnLineTable } from "./ReturnLineTable";
import { ReturnApproveDialog } from "./ReturnApproveDialog";
import { ReturnRejectDialog } from "./ReturnRejectDialog";
import { ReturnReceiveDialog } from "./ReturnReceiveDialog";
import { ReturnRestockDialog } from "./ReturnRestockDialog";
import { ReturnWriteOffDialog } from "./ReturnWriteOffDialog";
import { ReturnCancelDialog } from "./ReturnCancelDialog";
import { ReturnReverseDialog } from "./ReturnReverseDialog";
import { ReturnCompleteInspectionDialog } from "./ReturnCompleteInspectionDialog";
import { describeReturnStatus } from "@/utils/sales";
import { useState } from "react";
import type { ReturnOrder } from "@/types/sales";

interface ReturnDetailProps {
    tenantSlug: string;
    returnOrder: ReturnOrder;
    onBack: () => void;
    onRefresh: () => void;
}

export const ReturnDetail = ({ tenantSlug, returnOrder, onBack, onRefresh }: ReturnDetailProps) => {
    const [activeDialog, setActiveDialog] = useState<string | null>(null);

    return (
        <div className="sls-return-detail">
            <SalesPageHeader
                title={returnOrder.return_number}
                description={`Order: ${returnOrder.order_id}`}
                breadcrumbs={<button onClick={onBack} className="sls-btn-text">← Back to Returns</button>}
            />

            <div className="sls-grid sls-grid-cols-2 sls-mt-6">
                <div className="sls-card">
                    <h3 className="sls-card-title">Return Info</h3>
                    <div className="sls-detail-list">
                        <div className="sls-detail-row">
                            <span className="sls-detail-label">Status</span>
                            <SalesStatusTag descriptor={describeReturnStatus(returnOrder.status)} />
                        </div>
                        <div className="sls-detail-row">
                            <span className="sls-detail-label">Reason</span>
                            <span className="sls-capitalize">{returnOrder.reason.replace(/_/g, " ")}</span>
                        </div>
                        <div className="sls-detail-row">
                            <span className="sls-detail-label">Qty Returned</span>
                            <QuantityText value={returnOrder.quantity_returned} />
                        </div>
                        <div className="sls-detail-row">
                            <span className="sls-detail-label">Refund Amount</span>
                            <MoneyText value={returnOrder.refund_amount} currency={returnOrder.currency} />
                        </div>
                    </div>
                </div>

                <div className="sls-card sls-action-panel">
                    <h3 className="sls-card-title">Actions</h3>
                    <div className="sls-flex sls-gap-2 sls-flex-wrap">
                        {["requested", "pending_approval"].includes(returnOrder.status) && (
                            <>
                                <button className="sls-btn sls-btn-success sls-btn-sm" onClick={() => setActiveDialog("approve")}>Approve</button>
                                <button className="sls-btn sls-btn-danger sls-btn-sm" onClick={() => setActiveDialog("reject")}>Reject</button>
                            </>
                        )}
                        {returnOrder.status === "approved" && (
                            <button className="sls-btn sls-btn-primary sls-btn-sm" onClick={() => setActiveDialog("receive")}>Receive</button>
                        )}
                        {["received", "inspecting"].includes(returnOrder.status) && (
                            <>
                                <button className="sls-btn sls-btn-success sls-btn-sm" onClick={() => setActiveDialog("restock")}>Restock</button>
                                <button className="sls-btn sls-btn-warning sls-btn-sm" onClick={() => setActiveDialog("writeoff")}>Write Off</button>
                                <button className="sls-btn sls-btn-secondary sls-btn-sm" onClick={() => setActiveDialog("complete")}>Complete Inspection</button>
                            </>
                        )}
                        {!["completed", "cancelled", "rejected", "written_off"].includes(returnOrder.status) && (
                            <>
                                <button className="sls-btn sls-btn-danger sls-btn-sm" onClick={() => setActiveDialog("cancel")}>Cancel</button>
                                <button className="sls-btn sls-btn-danger sls-btn-sm" onClick={() => setActiveDialog("reverse")}>Reverse</button>
                            </>
                        )}
                    </div>
                </div>
            </div>

            <div className="sls-card sls-mt-6">
                <h3 className="sls-card-title">Return Lines</h3>
                <ReturnLineTable lines={returnOrder.lines || []} />
            </div>

            <ReturnApproveDialog tenantSlug={tenantSlug} returnId={returnOrder.id} isOpen={activeDialog === "approve"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
            <ReturnRejectDialog tenantSlug={tenantSlug} returnId={returnOrder.id} isOpen={activeDialog === "reject"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
            <ReturnReceiveDialog tenantSlug={tenantSlug} returnId={returnOrder.id} isOpen={activeDialog === "receive"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
            <ReturnRestockDialog tenantSlug={tenantSlug} returnId={returnOrder.id} isOpen={activeDialog === "restock"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
            <ReturnWriteOffDialog tenantSlug={tenantSlug} returnId={returnOrder.id} isOpen={activeDialog === "writeoff"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
            <ReturnCancelDialog tenantSlug={tenantSlug} returnId={returnOrder.id} isOpen={activeDialog === "cancel"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
            <ReturnReverseDialog tenantSlug={tenantSlug} returnId={returnOrder.id} isOpen={activeDialog === "reverse"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
            <ReturnCompleteInspectionDialog tenantSlug={tenantSlug} returnId={returnOrder.id} isOpen={activeDialog === "complete"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
        </div>
    );
};

export default ReturnDetail;