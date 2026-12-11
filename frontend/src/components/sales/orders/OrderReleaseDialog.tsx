// frontend/src/components/sales/orders/OrderReleaseDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog } from "../common";
import { useOrders } from "@/hooks/sales";

interface OrderReleaseDialogProps {
    tenantSlug: string;
    orderId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const OrderReleaseDialog = ({ tenantSlug, orderId, isOpen, onClose, onSuccess }: OrderReleaseDialogProps) => {
    const { release } = useOrders(tenantSlug);
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await release(orderId);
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
            title="Release Order Hold"
            description="Releasing this hold will resume processing for this order."
            confirmLabel="Release Hold"
            variant="primary"
            isLoading={isLoading}
        />
    );
};

export default OrderReleaseDialog;