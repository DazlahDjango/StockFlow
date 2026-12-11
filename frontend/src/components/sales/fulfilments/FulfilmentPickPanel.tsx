// frontend/src/components/sales/fulfilments/FulfilmentPickPanel.tsx

import { useState } from "react";
import { PlayCircle, CheckCircle, XCircle } from "lucide-react";
import { SalesScopeGuard } from "../common";
import { FulfilmentPickStartDialog } from "./FulfilmentPickStartDialog";
import { FulfilmentPickRecordDialog } from "./FulfilmentPickRecordDialog";
import { FulfilmentPickCompleteDialog } from "./FulfilmentPickCompleteDialog";
import { FulfilmentPickCancelDialog } from "./FulfilmentPickCancelDialog";
import type { Fulfilment } from "@/types/sales";

interface FulfilmentPickPanelProps {
    fulfilment: Fulfilment;
    onRefresh: () => void;
}

export const FulfilmentPickPanel = ({ fulfilment, onRefresh }: FulfilmentPickPanelProps) => {
    const [activeDialog, setActiveDialog] = useState<string | null>(null);

    return (
        <div className="sls-card sls-action-panel">
            <h3 className="sls-card-title">Picking</h3>
            <div className="sls-flex sls-gap-2 sls-flex-wrap">
                <SalesScopeGuard permissions={["sales.fulfilment.pick"]}>
                    {fulfilment.status === "pending" && (
                        <button className="sls-btn sls-btn-primary sls-btn-sm" onClick={() => setActiveDialog("start")}><PlayCircle size={14} /> Start Picking</button>
                    )}
                    {fulfilment.status === "picking" && (
                        <>
                            <button className="sls-btn sls-btn-secondary sls-btn-sm" onClick={() => setActiveDialog("record")}>Record Pick</button>
                            <button className="sls-btn sls-btn-success sls-btn-sm" onClick={() => setActiveDialog("complete")}><CheckCircle size={14} /> Complete</button>
                            <button className="sls-btn sls-btn-danger sls-btn-sm" onClick={() => setActiveDialog("cancel")}><XCircle size={14} /> Cancel</button>
                        </>
                    )}
                </SalesScopeGuard>
            </div>

            <FulfilmentPickStartDialog tenantSlug={fulfilment.tenant_id} fulfilmentId={fulfilment.id} isOpen={activeDialog === "start"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
            <FulfilmentPickRecordDialog tenantSlug={fulfilment.tenant_id} fulfilmentId={fulfilment.id} isOpen={activeDialog === "record"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
            <FulfilmentPickCompleteDialog tenantSlug={fulfilment.tenant_id} fulfilmentId={fulfilment.id} isOpen={activeDialog === "complete"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
            <FulfilmentPickCancelDialog tenantSlug={fulfilment.tenant_id} fulfilmentId={fulfilment.id} isOpen={activeDialog === "cancel"} onClose={() => setActiveDialog(null)} onSuccess={onRefresh} />
        </div>
    );
};

export default FulfilmentPickPanel;