// frontend/src/components/sales/orders/OrderConfirmDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog } from "../common";
import { useOrders } from "@/hooks/sales";

interface OrderConfirmDialogProps {
    tenantSlug: string;
    orderId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const OrderConfirmDialog = ({ tenantSlug, orderId, isOpen, onClose, onSuccess }: OrderConfirmDialogProps) => {
    const { confirm } = useOrders(tenantSlug);
    const [isLoading, setIsLoading] = useState(false);

    const handleConfirm = async () => {
        setIsLoading(true);
        try {
            await confirm(orderId, { skip_availability: false });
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
            onConfirm={handleConfirm}
            title="Confirm Order"
            description="Confirming this order will attempt to reserve stock for all lines. Do you wish to proceed?"
            confirmLabel="Confirm Order"
            variant="primary"
            isLoading={isLoading}
        />
    );
};

export default OrderConfirmDialog;