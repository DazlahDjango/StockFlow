// frontend/src/components/sales/orders/OrderCancellationPanel.tsx

import { Ban } from "lucide-react";
import { SalesScopeGuard, SalesStatusTag } from "../common";
import type { CancellationListItem } from "@/types/sales";

interface OrderCancellationPanelProps {
    cancellations: CancellationListItem[];
    onRequestCancellation: () => void;
    onApproveCancellation: (id: string) => void;
    onRejectCancellation: (id: string) => void;
}

export const OrderCancellationPanel = ({ cancellations, onRequestCancellation, onApproveCancellation, onRejectCancellation }: OrderCancellationPanelProps) => {
    return (
        <div className="sls-cancellation-panel sls-card">
            <div className="sls-flex sls-justify-between sls-items-center sls-mb-4">
                <h4 className="sls-card-title">Cancellation Requests</h4>
                <SalesScopeGuard permissions={["sales.order.cancel"]}>
                    <button className="sls-btn sls-btn-secondary sls-btn-sm" onClick={onRequestCancellation}><Ban size={14} /> Request Cancel</button>
                </SalesScopeGuard>
            </div>
            {cancellations.length === 0 ? (
                <p className="sls-text-muted sls-text-sm">No cancellation requests.</p>
            ) : (
                <div className="sls-flex-col sls-gap-2">
                    {cancellations.map((c) => (
                        <div key={c.id} className="sls-cancellation-item sls-flex sls-justify-between sls-items-center sls-p-3 sls-bg-elevated sls-rounded">
                            <div>
                                <span className="sls-text-sm sls-font-medium">{c.reason}</span>
                                <p className="sls-text-xs sls-text-muted">{new Date(c.created_at).toLocaleString()}</p>
                            </div>
                            <div className="sls-flex sls-gap-2">
                                <SalesStatusTag descriptor={{ label: c.status, tone: c.status === "completed" ? "success" : c.status === "rejected" ? "danger" : "warning" }} size="sm" />
                                {c.status === "requested" && (
                                    <>
                                        <button className="sls-btn-text sls-text-success" onClick={() => onApproveCancellation(c.id)}>Approve</button>
                                        <button className="sls-btn-text sls-text-danger" onClick={() => onRejectCancellation(c.id)}>Reject</button>
                                    </>
                                )}
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
};

export default OrderCancellationPanel;