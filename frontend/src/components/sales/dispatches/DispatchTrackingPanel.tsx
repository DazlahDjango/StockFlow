// frontend/src/components/sales/dispatches/DispatchTrackingPanel.tsx

import { useState } from "react";
import { CheckCircle, XCircle, Truck, AlertTriangle } from "lucide-react";
import { SalesScopeGuard } from "../common";
import { DispatchReadyDialog } from "./DispatchReadyDialog";
import { DispatchInTransitDialog } from "./DispatchInTransitDialog";
import { DispatchDeliveredDialog } from "./DispatchDeliveredDialog";
import { DispatchFailedDialog } from "./DispatchFailedDialog";
import { DispatchCancelDialog } from "./DispatchCancelDialog";
import type { Dispatch } from "@/types/sales";

interface DispatchTrackingPanelProps {
    dispatch: Dispatch;
    onRefresh: () => void;
}

export const DispatchTrackingPanel = ({ dispatch, onRefresh }: DispatchTrackingPanelProps) => {
    const [activeDialog, setActiveDialog] = useState<string | null>(null);

    return (
        <div className="sls-card sls-tracking-panel">
            <h3 className="sls-card-title">Tracking Actions</h3>
            <div className="sls-flex sls-gap-2 sls-flex-wrap">
                <SalesScopeGuard permissions={["sales.dispatch.confirm"]}>
                    {dispatch.status === "draft" && (
                        <button className="sls-btn sls-btn-primary sls-btn-sm" onClick={() => setActiveDialog("ready")}><Truck size={14} /> Mark Ready</button>
                    )}
                    {["draft", "ready"].includes(dispatch.status) && (
                        <button className="sls-btn sls-btn-success sls-btn-sm" onClick={() => setActiveDialog("transit")}><Truck size={14} /> In Transit</button>
                    )}
                    {dispatch.status === "in_transit" && (
                        <>
                            <button className="sls-btn sls-btn-success sls-btn-sm" onClick={() => setActiveDialog("delivered")}><CheckCircle size={14} /> Delivered</button>
                            <button className="sls-btn sls-btn-danger sls-btn-sm" onClick={() => setActiveDialog("failed")}><AlertTriangle size={14} /> Failed</button>
                        </>
                    )}
                    {!["delivered", "cancelled", "returned"].includes(dispatch.status) && (
                        <button className="sls-btn sls-btn-danger sls-btn-sm" onClick={() => setActiveDialog("cancel")}><XCircle size={14} /> Cancel</button>
                    )}
                </SalesScopeGuard>
            </div>

            <DispatchReadyDialog tenantSlug={dispatch.tenant_id} dispatchId={dispatch.id} isOpen={activeDialog === "ready"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
            <DispatchInTransitDialog tenantSlug={dispatch.tenant_id} dispatchId={dispatch.id} isOpen={activeDialog === "transit"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
            <DispatchDeliveredDialog tenantSlug={dispatch.tenant_id} dispatchId={dispatch.id} isOpen={activeDialog === "delivered"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
            <DispatchFailedDialog tenantSlug={dispatch.tenant_id} dispatchId={dispatch.id} isOpen={activeDialog === "failed"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
            <DispatchCancelDialog tenantSlug={dispatch.tenant_id} dispatchId={dispatch.id} isOpen={activeDialog === "cancel"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
        </div>
    );
};

export default DispatchTrackingPanel;