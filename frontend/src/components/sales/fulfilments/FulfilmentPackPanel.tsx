// frontend/src/components/sales/fulfilments/FulfilmentPackPanel.tsx

import { useState } from "react";
import { PlayCircle, CheckCircle, XCircle, AlertTriangle, RotateCcw } from "lucide-react";
import { SalesScopeGuard } from "../common";
import { FulfilmentPackStartDialog } from "./FulfilmentPackStartDialog";
import { FulfilmentPackRecordDialog } from "./FulfilmentPackRecordDialog";
import { FulfilmentPackCompleteDialog } from "./FulfilmentPackCompleteDialog";
import { FulfilmentPackReadyDialog } from "./FulfilmentPackReadyDialog";
import { FulfilmentPackFailDialog } from "./FulfilmentPackFailDialog";
import { FulfilmentCancelDialog } from "./FulfilmentCancelDialog";
import { FulfilmentFailDialog } from "./FulfilmentFailDialog";
import { FulfilmentReverseDialog } from "./FulfilmentReverseDialog";
import { FulfilmentReopenDialog } from "./FulfilmentReopenDialog";
import type { Fulfilment } from "@/types/sales";

interface FulfilmentPackPanelProps {
    fulfilment: Fulfilment;
    onRefresh: () => void;
}

export const FulfilmentPackPanel = ({ fulfilment, onRefresh }: FulfilmentPackPanelProps) => {
    const [activeDialog, setActiveDialog] = useState<string | null>(null);

    return (
        <div className="sls-card sls-action-panel sls-mt-4">
            <h3 className="sls-card-title">Packing & Dispatch Prep</h3>
            <div className="sls-flex sls-gap-2 sls-flex-wrap">
                <SalesScopeGuard permissions={["sales.fulfilment.pack"]}>
                    {fulfilment.status === "picked" && (
                        <button className="sls-btn sls-btn-primary sls-btn-sm" onClick={() => setActiveDialog("start")}><PlayCircle size={14} /> Start Packing</button>
                    )}
                    {fulfilment.status === "packing" && (
                        <>
                            <button className="sls-btn sls-btn-secondary sls-btn-sm" onClick={() => setActiveDialog("record")}>Record Pack</button>
                            <button className="sls-btn sls-btn-success sls-btn-sm" onClick={() => setActiveDialog("complete")}><CheckCircle size={14} /> Complete</button>
                            <button className="sls-btn sls-btn-danger sls-btn-sm" onClick={() => setActiveDialog("failpack")}><XCircle size={14} /> Fail Packing</button>
                        </>
                    )}
                    {fulfilment.status === "packed" && (
                        <button className="sls-btn sls-btn-success sls-btn-sm" onClick={() => setActiveDialog("ready")}><CheckCircle size={14} /> Ready for Dispatch</button>
                    )}
                    {["pending", "picking", "picked", "packing"].includes(fulfilment.status) && (
                        <button className="sls-btn sls-btn-danger sls-btn-sm" onClick={() => setActiveDialog("cancel")}><XCircle size={14} /> Cancel</button>
                    )}
                    {["packing", "picked"].includes(fulfilment.status) && (
                        <button className="sls-btn sls-btn-warning sls-btn-sm" onClick={() => setActiveDialog("fail")}><AlertTriangle size={14} /> Fail</button>
                    )}
                    {fulfilment.status === "dispatched" && (
                        <button className="sls-btn sls-btn-danger sls-btn-sm" onClick={() => setActiveDialog("reverse")}><RotateCcw size={14} /> Reverse</button>
                    )}
                    {["failed", "cancelled"].includes(fulfilment.status) && (
                        <button className="sls-btn sls-btn-secondary sls-btn-sm" onClick={() => setActiveDialog("reopen")}><RotateCcw size={14} /> Reopen</button>
                    )}
                </SalesScopeGuard>
            </div>

            <FulfilmentPackStartDialog tenantSlug={fulfilment.tenant_id} fulfilmentId={fulfilment.id} isOpen={activeDialog === "start"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
            <FulfilmentPackRecordDialog tenantSlug={fulfilment.tenant_id} fulfilmentId={fulfilment.id} isOpen={activeDialog === "record"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
            <FulfilmentPackCompleteDialog tenantSlug={fulfilment.tenant_id} fulfilmentId={fulfilment.id} isOpen={activeDialog === "complete"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
            <FulfilmentPackReadyDialog tenantSlug={fulfilment.tenant_id} fulfilmentId={fulfilment.id} isOpen={activeDialog === "ready"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
            <FulfilmentPackFailDialog tenantSlug={fulfilment.tenant_id} fulfilmentId={fulfilment.id} isOpen={activeDialog === "failpack"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
            <FulfilmentCancelDialog tenantSlug={fulfilment.tenant_id} fulfilmentId={fulfilment.id} isOpen={activeDialog === "cancel"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
            <FulfilmentFailDialog tenantSlug={fulfilment.tenant_id} fulfilmentId={fulfilment.id} isOpen={activeDialog === "fail"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
            <FulfilmentReverseDialog tenantSlug={fulfilment.tenant_id} fulfilmentId={fulfilment.id} isOpen={activeDialog === "reverse"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
            <FulfilmentReopenDialog tenantSlug={fulfilment.tenant_id} fulfilmentId={fulfilment.id} isOpen={activeDialog === "reopen"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
        </div>
    );
};

export default FulfilmentPackPanel;