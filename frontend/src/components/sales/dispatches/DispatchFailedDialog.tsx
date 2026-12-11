// frontend/src/components/sales/dispatches/DispatchFailedDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useDispatches } from "@/hooks/sales";

interface DispatchFailedDialogProps {
    tenantSlug: string;
    dispatchId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const DispatchFailedDialog = ({ tenantSlug, dispatchId, isOpen, onClose, onSuccess }: DispatchFailedDialogProps) => {
    const { markFailed } = useDispatches(tenantSlug);
    const [reason, setReason] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await markFailed(dispatchId, { reason });
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Mark Failed" description={
            <div className="sls-mt-4">
                <SalesFormField label="Reason for Failure" required>
                    <textarea className="sls-textarea" rows={2} value={reason} onChange={(e) => setReason(e.target.value)} />
                </SalesFormField>
            </div>
        } confirmLabel="Mark Failed" variant="danger" isLoading={isLoading} />
    );
};

export default DispatchFailedDialog;