// frontend/src/components/sales/fulfilments/FulfilmentPickStartDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog } from "../common";
import { useFulfilments } from "@/hooks/sales";

interface FulfilmentPickStartDialogProps {
    tenantSlug: string;
    fulfilmentId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const FulfilmentPickStartDialog = ({ tenantSlug, fulfilmentId, isOpen, onClose, onSuccess }: FulfilmentPickStartDialogProps) => {
    const { startPicking } = useFulfilments(tenantSlug);
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await startPicking(fulfilmentId, {});
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Start Picking" description="Begin the picking process for this fulfilment." confirmLabel="Start" variant="primary" isLoading={isLoading} />
    );
};

export default FulfilmentPickStartDialog;