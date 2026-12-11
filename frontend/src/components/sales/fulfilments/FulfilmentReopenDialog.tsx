// frontend/src/components/sales/fulfilments/FulfilmentReopenDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog } from "../common";
import { useFulfilments } from "@/hooks/sales";

interface FulfilmentReopenDialogProps {
    tenantSlug: string;
    fulfilmentId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const FulfilmentReopenDialog = ({ tenantSlug, fulfilmentId, isOpen, onClose, onSuccess }: FulfilmentReopenDialogProps) => {
    const { reopen } = useFulfilments(tenantSlug);
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await reopen(fulfilmentId);
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Reopen Fulfilment" description="Reopen this fulfilment to allow processing again." confirmLabel="Reopen" variant="primary" isLoading={isLoading} />
    );
};

export default FulfilmentReopenDialog;