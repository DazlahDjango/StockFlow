// frontend/src/components/sales/orders/OrderCancelDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useOrders } from "@/hooks/sales";

interface OrderCancelDialogProps {
    tenantSlug: string;
    orderId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const OrderCancelDialog = ({ tenantSlug, orderId, isOpen, onClose, onSuccess }: OrderCancelDialogProps) => {
    const { cancel } = useOrders(tenantSlug);
    const [reason, setReason] = useState("");
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState("");

    const handleCancel = async () => {
        if (!reason.trim()) {
            setError("A reason is required.");
            return;
        }
        setIsLoading(true);
        try {
            await cancel(orderId, { reason });
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsLoading(false);
            onClose();
        }
    };

    return (
        <SalesConfirmDialog
            isOpen={isOpen}
            onClose={onClose}
            onConfirm={handleCancel}
            title="Cancel Order"
            description={
                <div className="sls-mt-4">
                    <p className="sls-mb-4">Cancelling this order will release any reserved stock. This action cannot be undone.</p>
                    <SalesFormField label="Reason for Cancellation" required error={error}>
                        <textarea className="sls-textarea" rows={3} value={reason} onChange={(e) => setReason(e.target.value)} />
                    </SalesFormField>
                </div>
            }
            confirmLabel="Cancel Order"
            variant="danger"
            isLoading={isLoading}
        />
    );
};

export default OrderCancelDialog;