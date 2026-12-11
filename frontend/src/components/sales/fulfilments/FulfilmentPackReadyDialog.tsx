// frontend/src/components/sales/fulfilments/FulfilmentPackReadyDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog } from "../common";
import { useFulfilments } from "@/hooks/sales";

interface FulfilmentPackReadyDialogProps {
    tenantSlug: string;
    fulfilmentId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const FulfilmentPackReadyDialog = ({ tenantSlug, fulfilmentId, isOpen, onClose, onSuccess }: FulfilmentPackReadyDialogProps) => {
    const { markReadyForDispatch } = useFulfilments(tenantSlug);
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await markReadyForDispatch(fulfilmentId);
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Ready for Dispatch" description="Mark this fulfilment as ready for dispatch. This will allow a dispatch record to be created." confirmLabel="Mark Ready" variant="primary" isLoading={isLoading} />
    );
};

export default FulfilmentPackReadyDialog;