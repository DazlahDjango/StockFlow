// frontend/src/components/sales/returns/ReturnRestockDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog } from "../common";
import { useReturns } from "@/hooks/sales";

interface ReturnRestockDialogProps {
    tenantSlug: string;
    returnId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const ReturnRestockDialog = ({ tenantSlug, returnId, isOpen, onClose, onSuccess }: ReturnRestockDialogProps) => {
    const { restock } = useReturns(tenantSlug);
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await restock(returnId);
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Restock Items" description="This will add the return quantities back into inventory stock for lines marked 'restock'." confirmLabel="Restock" variant="primary" isLoading={isLoading} />
    );
};

export default ReturnRestockDialog;