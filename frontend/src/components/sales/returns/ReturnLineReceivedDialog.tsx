// frontend/src/components/sales/returns/ReturnLineReceivedDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useReturns } from "@/hooks/sales";

interface ReturnLineReceivedDialogProps {
    tenantSlug: string;
    returnId: string;
    lineId: string;
    maxQuantity: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const ReturnLineReceivedDialog = ({ tenantSlug, returnId, lineId, maxQuantity, isOpen, onClose, onSuccess }: ReturnLineReceivedDialogProps) => {
    const { recordLineReceived } = useReturns(tenantSlug);
    const [quantity, setQuantity] = useState(maxQuantity);
    const [notes, setNotes] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await recordLineReceived(returnId, { line_id: lineId, quantity, notes });
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Record Line Received" description={
            <div className="sls-mt-4">
                <SalesFormField label="Quantity Received" required>
                    <input type="number" className="sls-input" step="0.001" max={maxQuantity} value={quantity} onChange={(e) => setQuantity(e.target.value)} />
                </SalesFormField>
                <SalesFormField label="Notes">
                    <textarea className="sls-textarea" rows={2} value={notes} onChange={(e) => setNotes(e.target.value)} />
                </SalesFormField>
            </div>
        } confirmLabel="Record" variant="primary" isLoading={isLoading} />
    );
};

export default ReturnLineReceivedDialog;