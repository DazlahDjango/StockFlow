// frontend/src/components/sales/orders/OrderCancellationRequestDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useOrderCancellations } from "@/hooks/sales";
import type { CancellationReason } from "@/types/sales";

interface OrderCancellationRequestDialogProps {
    tenantSlug: string;
    orderId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const OrderCancellationRequestDialog = ({ tenantSlug, orderId, isOpen, onClose, onSuccess }: OrderCancellationRequestDialogProps) => {
    const { request } = useOrderCancellations(tenantSlug);
    const [reason, setReason] = useState<CancellationReason>("customer_request");
    const [details, setDetails] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await request({ order_id: orderId, reason, reason_details: details });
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
            title="Request Order Cancellation"
            description={
                <div className="sls-mt-4">
                    <SalesFormField label="Reason" required>
                        <select className="sls-select" value={reason} onChange={(e) => setReason(e.target.value as CancellationReason)}>
                            <option value="customer_request">Customer Request</option>
                            <option value="out_of_stock">Out of Stock</option>
                            <option value="payment_failed">Payment Failed</option>
                            <option value="pricing_error">Pricing Error</option>
                            <option value="duplicate_order">Duplicate Order</option>
                            <option value="other">Other</option>
                        </select>
                    </SalesFormField>
                    {reason === "other" && (
                        <SalesFormField label="Details" required>
                            <textarea className="sls-textarea" rows={2} value={details} onChange={(e) => setDetails(e.target.value)} required />
                        </SalesFormField>
                    )}
                </div>
            }
            confirmLabel="Request Cancellation"
            variant="warning"
            isLoading={isLoading}
        />
    );
};

export default OrderCancellationRequestDialog;