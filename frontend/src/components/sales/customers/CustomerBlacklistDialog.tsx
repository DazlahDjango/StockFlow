// frontend/src/components/sales/customers/CustomerBlacklistDialog.tsx

import { useState } from "react";
import { SalesConfirmDialog, SalesFormField } from "../common";
import { useCustomers } from "@/hooks/sales";

interface CustomerBlacklistDialogProps {
    tenantSlug: string;
    customerId: string;
    isOpen: boolean;
    onClose: () => void;
    onSuccess: () => void;
}

export const CustomerBlacklistDialog = ({ tenantSlug, customerId, isOpen, onClose, onSuccess }: CustomerBlacklistDialogProps) => {
    const { blacklist } = useCustomers(tenantSlug);
    const [reason, setReason] = useState("");
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState("");

    const handleSubmit = async () => {
        if (!reason.trim()) {
            setError("A reason is required.");
            return;
        }
        setIsLoading(true);
        try {
            await blacklist(customerId, { reason });
            onSuccess();
            setReason("");
            setError("");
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
            title="Blacklist Customer"
            description={
                <div className="sls-mt-4">
                    <p className="sls-mb-4">Blacklisting this customer will prevent them from placing new orders. Please provide a reason.</p>
                    <SalesFormField label="Reason for Blacklisting" required error={error}>
                        <textarea className="sls-textarea" rows={3} value={reason} onChange={(e) => setReason(e.target.value)} placeholder="e.g., Payment defaults, Fraud..." />
                    </SalesFormField>
                </div>
            }
            confirmLabel="Confirm Blacklist"
            variant="danger"
            isLoading={isLoading}
        />
    );
};

export default CustomerBlacklistDialog;