// frontend/src/components/sales/customers/CustomerDeleteDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog } from "../common";
import { useCustomers } from "@/hooks/sales";

interface CustomerDeleteDialogProps {
    tenantSlug: string;
    customerId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const CustomerDeleteDialog = ({ tenantSlug, customerId, isOpen, onClose, onSuccess }: CustomerDeleteDialogProps) => {
    const { remove } = useCustomers(tenantSlug);
    const [isLoading, setIsLoading] = useState(false);

    const handleDelete = async () => {
        setIsLoading(true);
        try {
            await remove(customerId);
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
            onConfirm={handleDelete}
            title="Delete Customer"
            description="Are you sure you want to delete this customer? This action cannot be undone. All associated records will remain but the customer profile will be permanently removed."
            confirmLabel="Delete Customer"
            variant="danger"
            isLoading={isLoading}
        />
    );
};

export default CustomerDeleteDialog;