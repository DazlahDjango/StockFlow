// frontend/src/components/sales/fulfilments/FulfilmentFailDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useFulfilments } from "@/hooks/sales";

interface FulfilmentFailDialogProps {
    tenantSlug: string;
    fulfilmentId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const FulfilmentFailDialog = ({ tenantSlug, fulfilmentId, isOpen, onClose, onSuccess }: FulfilmentFailDialogProps) => {
    const { fail } = useFulfilments(tenantSlug);
    const [reason, setReason] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await fail(fulfilmentId, { reason });
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Fail Fulfilment" description={
            <div className="sls-mt-4">
                <SalesFormField label="Reason for Failure" required>
                    <textarea className="sls-textarea" rows={2} value={reason} onChange={(e) => setReason(e.target.value)} />
                </SalesFormField>
            </div>
        } confirmLabel="Fail Fulfilment" variant="danger" isLoading={isLoading} />
    );
};

export default FulfilmentFailDialog;