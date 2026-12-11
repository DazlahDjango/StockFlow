// frontend/src/components/sales/fulfilments/FulfilmentPickCancelDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useFulfilments } from "@/hooks/sales";

interface FulfilmentPickCancelDialogProps {
    tenantSlug: string;
    fulfilmentId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const FulfilmentPickCancelDialog = ({ tenantSlug, fulfilmentId, isOpen, onClose, onSuccess }: FulfilmentPickCancelDialogProps) => {
    const { cancelPicking } = useFulfilments(tenantSlug);
    const [reason, setReason] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await cancelPicking(fulfilmentId, { reason });
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Cancel Picking" description={
            <div className="sls-mt-4">
                <SalesFormField label="Reason for Cancellation" required>
                    <textarea className="sls-textarea" rows={2} value={reason} onChange={(e) => setReason(e.target.value)} />
                </SalesFormField>
            </div>
        } confirmLabel="Cancel Picking" variant="danger" isLoading={isLoading} />
    );
};

export default FulfilmentPickCancelDialog;