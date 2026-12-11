// frontend/src/components/sales/fulfilments/FulfilmentCancelDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useFulfilments } from "@/hooks/sales";

interface FulfilmentCancelDialogProps {
    tenantSlug: string;
    fulfilmentId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const FulfilmentCancelDialog = ({ tenantSlug, fulfilmentId, isOpen, onClose, onSuccess }: FulfilmentCancelDialogProps) => {
    const { cancel } = useFulfilments(tenantSlug);
    const [reason, setReason] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await cancel(fulfilmentId, { reason });
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Cancel Fulfilment" description={
            <div className="sls-mt-4">
                <SalesFormField label="Reason for Cancellation" required>
                    <textarea className="sls-textarea" rows={2} value={reason} onChange={(e) => setReason(e.target.value)} />
                </SalesFormField>
            </div>
        } confirmLabel="Cancel Fulfilment" variant="danger" isLoading={isLoading} />
    );
};

export default FulfilmentCancelDialog;