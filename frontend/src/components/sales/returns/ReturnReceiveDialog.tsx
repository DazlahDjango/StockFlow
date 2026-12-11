// frontend/src/components/sales/returns/ReturnReceiveDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useReturns } from "@/hooks/sales";

interface ReturnReceiveDialogProps {
    tenantSlug: string;
    returnId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const ReturnReceiveDialog = ({ tenantSlug, returnId, isOpen, onClose, onSuccess }: ReturnReceiveDialogProps) => {
    const { receive } = useReturns(tenantSlug);
    const [notes, setNotes] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await receive(returnId, { notes });
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Receive Return" description={
            <div className="sls-mt-4">
                <SalesFormField label="Notes">
                    <textarea className="sls-textarea" rows={2} value={notes} onChange={(e) => setNotes(e.target.value)} />
                </SalesFormField>
            </div>
        } confirmLabel="Receive" variant="primary" isLoading={isLoading} />
    );
};

export default ReturnReceiveDialog;