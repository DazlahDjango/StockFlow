// frontend/src/components/sales/fulfilments/FulfilmentPackRecordDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useFulfilments } from "@/hooks/sales";

interface FulfilmentPackRecordDialogProps {
    tenantSlug: string;
    fulfilmentId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const FulfilmentPackRecordDialog = ({ tenantSlug, fulfilmentId, isOpen, onClose, onSuccess }: FulfilmentPackRecordDialogProps) => {
    const { recordPack } = useFulfilments(tenantSlug);
    const [quantity, setQuantity] = useState("");
    const [notes, setNotes] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await recordPack(fulfilmentId, { quantity, notes });
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Record Pack" description={
            <div className="sls-mt-4">
                <SalesFormField label="Quantity Packed" required>
                    <input type="number" className="sls-input" step="0.001" value={quantity} onChange={(e) => setQuantity(e.target.value)} />
                </SalesFormField>
                <SalesFormField label="Notes">
                    <textarea className="sls-textarea" rows={2} value={notes} onChange={(e) => setNotes(e.target.value)} />
                </SalesFormField>
            </div>
        } confirmLabel="Record" variant="primary" isLoading={isLoading} />
    );
};

export default FulfilmentPackRecordDialog;