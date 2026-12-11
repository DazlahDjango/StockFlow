// frontend/src/components/sales/dispatches/DispatchDeliveredDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useDispatches } from "@/hooks/sales";

interface DispatchDeliveredDialogProps {
    tenantSlug: string;
    dispatchId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const DispatchDeliveredDialog = ({ tenantSlug, dispatchId, isOpen, onClose, onSuccess }: DispatchDeliveredDialogProps) => {
    const { markDelivered } = useDispatches(tenantSlug);
    const [notes, setNotes] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await markDelivered(dispatchId, { notes });
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Mark Delivered" description={
            <div className="sls-mt-4">
                <p className="sls-mb-4">Confirm the delivery.</p>
                <SalesFormField label="Delivery Notes">
                    <textarea className="sls-textarea" rows={2} value={notes} onChange={(e) => setNotes(e.target.value)} />
                </SalesFormField>
            </div>
        } confirmLabel="Mark Delivered" variant="primary" isLoading={isLoading} />
    );
};

export default DispatchDeliveredDialog;