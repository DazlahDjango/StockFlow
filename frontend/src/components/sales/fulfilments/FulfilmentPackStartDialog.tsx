// frontend/src/components/sales/fulfilments/FulfilmentPackStartDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog } from "../common";
import { useFulfilments } from "@/hooks/sales";

interface FulfilmentPackStartDialogProps {
    tenantSlug: string;
    fulfilmentId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const FulfilmentPackStartDialog = ({ tenantSlug, fulfilmentId, isOpen, onClose, onSuccess }: FulfilmentPackStartDialogProps) => {
    const { startPacking } = useFulfilments(tenantSlug);
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await startPacking(fulfilmentId);
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Start Packing" description="Begin the packing process for this fulfilment." confirmLabel="Start" variant="primary" isLoading={isLoading} />
    );
};

export default FulfilmentPackStartDialog;