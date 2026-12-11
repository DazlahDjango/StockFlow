// frontend/src/components/sales/dispatches/DispatchInTransitDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog } from "../common";
import { useDispatches } from "@/hooks/sales";

interface DispatchInTransitDialogProps {
    tenantSlug: string;
    dispatchId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const DispatchInTransitDialog = ({ tenantSlug, dispatchId, isOpen, onClose, onSuccess }: DispatchInTransitDialogProps) => {
    const { markInTransit } = useDispatches(tenantSlug);
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await markInTransit(dispatchId);
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Mark In Transit" description="This will deduct the dispatched quantities from stock. Proceed?" confirmLabel="Ship Now" variant="primary" isLoading={isLoading} />
    );
};

export default DispatchInTransitDialog;