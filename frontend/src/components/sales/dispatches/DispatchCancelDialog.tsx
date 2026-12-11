// frontend/src/components/sales/dispatches/DispatchCancelDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useDispatches } from "@/hooks/sales";

interface DispatchCancelDialogProps {
    tenantSlug: string;
    dispatchId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const DispatchCancelDialog = ({ tenantSlug, dispatchId, isOpen, onClose, onSuccess }: DispatchCancelDialogProps) => {
    const { cancel } = useDispatches(tenantSlug);
    const [reason, setReason] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await cancel(dispatchId, { reason });
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Cancel Dispatch" description={
            <div className="sls-mt-4">
                <SalesFormField label="Reason for Cancellation" required>
                    <textarea className="sls-textarea" rows={2} value={reason} onChange={(e) => setReason(e.target.value)} />
                </SalesFormField>
            </div>
        } confirmLabel="Cancel Dispatch" variant="danger" isLoading={isLoading} />
    );
};

export default DispatchCancelDialog;