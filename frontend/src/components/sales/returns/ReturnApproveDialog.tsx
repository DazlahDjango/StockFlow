// frontend/src/components/sales/returns/ReturnApproveDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog } from "../common";
import { useReturns } from "@/hooks/sales";

interface ReturnApproveDialogProps {
    tenantSlug: string;
    returnId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const ReturnApproveDialog = ({ tenantSlug, returnId, isOpen, onClose, onSuccess }: ReturnApproveDialogProps) => {
    const { approve } = useReturns(tenantSlug);
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await approve(returnId, { action: "approve" });
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog isOpen={isOpen} onClose={onClose} onConfirm={handleSubmit} title="Approve Return" description="Approve this return request to proceed with receiving." confirmLabel="Approve" variant="primary" isLoading={isLoading} />
    );
};

export default ReturnApproveDialog;