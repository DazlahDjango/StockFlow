// frontend/src/components/sales/orders/OrderApprovalDecisionDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useOrderApproval } from "@/hooks/sales";

interface OrderApprovalDecisionDialogProps {
    tenantSlug: string;
    orderId: string;
    action: "approve" | "reject" | "escalate" | "withdraw";
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const OrderApprovalDecisionDialog = ({ tenantSlug, orderId, action, isOpen, onClose, onSuccess }: OrderApprovalDecisionDialogProps) => {
    const { approve, reject, escalate, withdraw } = useOrderApproval(tenantSlug);
    const [notes, setNotes] = useState("");
    const [reason, setReason] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            const payload = { action, notes, reason };
            if (action === "approve") await approve(orderId, payload);
            if (action === "reject") await reject(orderId, payload);
            if (action === "escalate") await escalate(orderId, payload);
            if (action === "withdraw") await withdraw(orderId, payload);
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog
            isOpen={isOpen}
            onClose={onClose}
            onConfirm={handleSubmit}
            title={`${action.charAt(0).toUpperCase() + action.slice(1)} Order`}
            description={
                <div className="sls-mt-4">
                    <SalesFormField label="Notes">
                        <textarea className="sls-textarea" rows={2} value={notes} onChange={(e) => setNotes(e.target.value)} />
                    </SalesFormField>
                    {action === "reject" && (
                        <SalesFormField label="Reason" required>
                            <textarea className="sls-textarea" rows={2} value={reason} onChange={(e) => setReason(e.target.value)} required />
                        </SalesFormField>
                    )}
                </div>
            }
            confirmLabel={action.charAt(0).toUpperCase() + action.slice(1)}
            variant={action === "reject" ? "danger" : "primary"}
            isLoading={isLoading}
        />
    );
};

export default OrderApprovalDecisionDialog;