// frontend/src/components/sales/orders/OrderHoldDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useOrders } from "@/hooks/sales";

interface OrderHoldDialogProps {
    tenantSlug: string;
    orderId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const OrderHoldDialog = ({ tenantSlug, orderId, isOpen, onClose, onSuccess }: OrderHoldDialogProps) => {
    const { hold } = useOrders(tenantSlug);
    const [reason, setReason] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await hold(orderId, { reason });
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
            onConfirm={handleSubmit}
            title="Place Order on Hold"
            description={
                <div className="sls-mt-4">
                    <p className="sls-mb-4">Placing this order on hold will pause all processing.</p>
                    <SalesFormField label="Reason (Optional)">
                        <textarea className="sls-textarea" rows={2} value={reason} onChange={(e) => setReason(e.target.value)} />
                    </SalesFormField>
                </div>
            }
            confirmLabel="Hold Order"
            variant="warning"
            isLoading={isLoading}
        />
    );
};

export default OrderHoldDialog;