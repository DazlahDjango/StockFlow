// frontend/src/components/sales/fulfilments/FulfilmentPickCompleteDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useFulfilments } from "@/hooks/sales";

interface FulfilmentPickCompleteDialogProps {
    tenantSlug: string;
    fulfilmentId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const FulfilmentPickCompleteDialog = ({ tenantSlug, fulfilmentId, isOpen, onClose, onSuccess }: FulfilmentPickCompleteDialogProps) => {
    const { completePicking } = useFulfilments(tenantSlug);
    const [notes, setNotes] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await completePicking(fulfilmentId, { notes });
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Complete Picking" description={
            <div className="sls-mt-4">
                <p className="sls-mb-4">Confirm that picking is complete.</p>
                <SalesFormField label="Notes (Optional)">
                    <textarea className="sls-textarea" rows={2} value={notes} onChange={(e) => setNotes(e.target.value)} />
                </SalesFormField>
            </div>
        } confirmLabel="Complete" variant="primary" isLoading={isLoading} />
    );
};

export default FulfilmentPickCompleteDialog;