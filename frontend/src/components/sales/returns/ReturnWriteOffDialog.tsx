// frontend/src/components/sales/returns/ReturnWriteOffDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useReturns } from "@/hooks/sales";

interface ReturnWriteOffDialogProps {
    tenantSlug: string;
    returnId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const ReturnWriteOffDialog = ({ tenantSlug, returnId, isOpen, onClose, onSuccess }: ReturnWriteOffDialogProps) => {
    const { writeOff } = useReturns(tenantSlug);
    const [reason, setReason] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await writeOff(returnId, { reason });
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Write Off Items" description={
            <div className="sls-mt-4">
                <p className="sls-mb-4">This will mark non-restock items as written off.</p>
                <SalesFormField label="Reason" required>
                    <textarea className="sls-textarea" rows={2} value={reason} onChange={(e) => setReason(e.target.value)} />
                </SalesFormField>
            </div>
        } confirmLabel="Write Off" variant="danger" isLoading={isLoading} />
    );
};

export default ReturnWriteOffDialog;