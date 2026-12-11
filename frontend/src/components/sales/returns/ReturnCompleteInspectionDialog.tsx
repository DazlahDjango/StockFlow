// frontend/src/components/sales/returns/ReturnCompleteInspectionDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useReturns } from "@/hooks/sales";

interface ReturnCompleteInspectionDialogProps {
    tenantSlug: string;
    returnId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const ReturnCompleteInspectionDialog = ({ tenantSlug, returnId, isOpen, onClose, onSuccess }: ReturnCompleteInspectionDialogProps) => {
    const { completeInspection } = useReturns(tenantSlug);
    const [notes, setNotes] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await completeInspection(returnId, { notes });
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Complete Inspection" description={
            <div className="sls-mt-4">
                <p className="sls-mb-4">Confirm that all items have been inspected and dispositions assigned.</p>
                <SalesFormField label="Notes">
                    <textarea className="sls-textarea" rows={2} value={notes} onChange={(e) => setNotes(e.target.value)} />
                </SalesFormField>
            </div>
        } confirmLabel="Complete" variant="primary" isLoading={isLoading} />
    );
};

export default ReturnCompleteInspectionDialog;