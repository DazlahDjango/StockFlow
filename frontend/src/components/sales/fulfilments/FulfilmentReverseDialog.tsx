// frontend/src/components/sales/fulfilments/FulfilmentReverseDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useFulfilments } from "@/hooks/sales";

interface FulfilmentReverseDialogProps {
    tenantSlug: string;
    fulfilmentId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const FulfilmentReverseDialog = ({ tenantSlug, fulfilmentId, isOpen, onClose, onSuccess }: FulfilmentReverseDialogProps) => {
    const { reverse } = useFulfilments(tenantSlug);
    const [reason, setReason] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await reverse(fulfilmentId, { reason });
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Reverse Fulfilment" description={
            <div className="sls-mt-4">
                <SalesFormField label="Reversal Reason" required>
                    <textarea className="sls-textarea" rows={2} value={reason} onChange={(e) => setReason(e.target.value)} />
                </SalesFormField>
            </div>
        } confirmLabel="Reverse" variant="danger" isLoading={isLoading} />
    );
};

export default FulfilmentReverseDialog;