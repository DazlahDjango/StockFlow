// frontend/src/components/sales/customers/CustomerStatusDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useCustomers } from "@/hooks/sales";
import type { CustomerStatus } from "@/types/sales";

interface CustomerStatusDialogProps {
    tenantSlug: string;
    customerId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const CustomerStatusDialog = ({ tenantSlug, customerId, isOpen, onClose, onSuccess }: CustomerStatusDialogProps) => {
    const { changeStatus } = useCustomers(tenantSlug);
    const [status, setStatus] = useState<CustomerStatus>("active");
    const [reason, setReason] = useState("");
    const [isLoading, setIsLoading] = useState(false);

    const handleSubmit = async () => {
        setIsLoading(true);
        try {
            await changeStatus(customerId, { status, reason });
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
            title="Change Customer Status"
            description={
                <div className="sls-mt-4">
                    <SalesFormField label="New Status" required>
                        <select className="sls-select" value={status} onChange={(e) => setStatus(e.target.value as CustomerStatus)}>
                            <option value="active">Active</option>
                            <option value="inactive">Inactive</option>
                            <option value="suspended">Suspended</option>
                            <option value="prospect">Prospect</option>
                        </select>
                    </SalesFormField>
                    <SalesFormField label="Reason (Optional)">
                        <textarea className="sls-textarea" rows={2} value={reason} onChange={(e) => setReason(e.target.value)} />
                    </SalesFormField>
                </div>
            }
            confirmLabel="Update Status"
            variant="primary"
            isLoading={isLoading}
        />
    );
};

export default CustomerStatusDialog;