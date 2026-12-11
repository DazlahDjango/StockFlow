// frontend/src/components/sales/returns/ReturnRejectDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useReturns } from "@/hooks/sales";

interface ReturnRejectDialogProps {
    tenantSlug: string;
    returnId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const ReturnRejectDialog = ({ tenantSlug, returnId, isOpen, onClose, onSuccess }: ReturnRejectDialogProps) => {
    const { reject } = useReturns(tenantSlug);
    const [reason, setReason] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await reject(returnId, { action: "reject", reason });
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Reject Return" description={
            <div className="sls-mt-4">
                <SalesFormField label="Reason for Rejection" required>
                    <textarea className="sls-textarea" rows={2} value={reason} onChange={(e) => setReason(e.target.value)} />
                </SalesFormField>
            </div>
        } confirmLabel="Reject" variant="danger" isLoading={isLoading} />
    );
};

export default ReturnRejectDialog;