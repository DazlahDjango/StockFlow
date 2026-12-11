// frontend/src/components/sales/returns/ReturnReverseDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useReturns } from "@/hooks/sales";

interface ReturnReverseDialogProps {
    tenantSlug: string;
    returnId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const ReturnReverseDialog = ({ tenantSlug, returnId, isOpen, onClose, onSuccess }: ReturnReverseDialogProps) => {
    const { reverse } = useReturns(tenantSlug);
    const [reason, setReason] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await reverse(returnId, { reason });
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Reverse Return" description={
            <div className="sls-mt-4">
                <SalesFormField label="Reversal Reason" required>
                    <textarea className="sls-textarea" rows={2} value={reason} onChange={(e) => setReason(e.target.value)} />
                </SalesFormField>
            </div>
        } confirmLabel="Reverse Return" variant="danger" isLoading={isLoading} />
    );
};

export default ReturnReverseDialog;