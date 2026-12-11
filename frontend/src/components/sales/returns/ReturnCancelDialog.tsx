// frontend/src/components/sales/returns/ReturnCancelDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useReturns } from "@/hooks/sales";

interface ReturnCancelDialogProps {
    tenantSlug: string;
    returnId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const ReturnCancelDialog = ({ tenantSlug, returnId, isOpen, onClose, onSuccess }: ReturnCancelDialogProps) => {
    const { cancel } = useReturns(tenantSlug);
    const [reason, setReason] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await cancel(returnId, { reason });
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Cancel Return" description={
            <div className="sls-mt-4">
                <p className="sls-mb-4">Cancelling this return is permanent.</p>
                <SalesFormField label="Reason" required>
                    <textarea className="sls-textarea" rows={2} value={reason} onChange={(e) => setReason(e.target.value)} />
                </SalesFormField>
            </div>
        } confirmLabel="Cancel Return" variant="danger" isLoading={isLoading} />
    );
};

export default ReturnCancelDialog;