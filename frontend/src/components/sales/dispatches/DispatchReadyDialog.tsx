// frontend/src/components/sales/dispatches/DispatchReadyDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog } from "../common";
import { useDispatches } from "@/hooks/sales";

interface DispatchReadyDialogProps {
    tenantSlug: string;
    dispatchId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const DispatchReadyDialog = ({ tenantSlug, dispatchId, isOpen, onClose, onSuccess }: DispatchReadyDialogProps) => {
    const { markReady } = useDispatches(tenantSlug);
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await markReady(dispatchId);
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Mark Ready" description="Mark this dispatch as ready for transit." confirmLabel="Mark Ready" variant="primary" isLoading={isLoading} />
    );
};

export default DispatchReadyDialog;