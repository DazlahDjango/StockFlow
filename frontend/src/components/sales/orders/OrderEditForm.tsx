// frontend/src/components/sales/orders/OrderEditForm.tsx

import { useState } from "react";
import { SalesFormField, SalesFormActions } from "../common";
import { useOrders } from "@/hooks/sales";
import type { SalesOrder, SalesOrderUpdatePayload } from "@/types/sales";

interface OrderEditFormProps {
    tenantSlug: string;
    order: SalesOrder;
    onSuccess: () => void;
    onCancel: () => void;
}

export const OrderEditForm = ({ tenantSlug, order, onSuccess, onCancel }: OrderEditFormProps) => {
    const { update } = useOrders(tenantSlug);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [isDirty, setIsDirty] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [formData, setFormData] = useState<SalesOrderUpdatePayload>({
        notes: order.notes,
        internal_notes: order.internal_notes,
    });

    const handleChange = (field: keyof SalesOrderUpdatePayload, value: string) => {
        setFormData((prev) => ({ ...prev, [field]: value }));
        setIsDirty(true);
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsSubmitting(true);
        setError(null);
        try {
            await update(order.id, formData);
            onSuccess();
        } catch (err: any) {
            setError(err.message || "Failed to update order.");
        } finally {
            setIsSubmitting(false);
        }
    };

    return (
        <form onSubmit={handleSubmit} className="sls-form">
            {error && <div className="sls-alert sls-alert-error">{error}</div>}

            <SalesFormField label="Customer Notes">
                <textarea className="sls-textarea" rows={3} value={formData.notes} onChange={(e) => handleChange("notes", e.target.value)} />
            </SalesFormField>
            <SalesFormField label="Internal Notes">
                <textarea className="sls-textarea" rows={3} value={formData.internal_notes} onChange={(e) => handleChange("internal_notes", e.target.value)} />
            </SalesFormField>

            <SalesFormActions submitLabel="Save Changes" onCancel={onCancel} isSubmitting={isSubmitting} isDirty={isDirty} />
        </form>
    );
};

export default OrderEditForm;