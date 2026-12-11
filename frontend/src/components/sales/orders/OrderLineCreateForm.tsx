// frontend/src/components/sales/orders/OrderLineCreateForm.tsx

import { useState } from "react";
import { SalesFormField, SalesFormActions } from "../common";
import { useOrderLines } from "@/hooks/sales";
import type { SalesOrderLineCreatePayload } from "@/types/sales";

interface OrderLineCreateFormProps {
    tenantSlug: string;
    orderId: string;
    onSuccess: () => void;
    onCancel: () => void;
}

export const OrderLineCreateForm = ({ tenantSlug, orderId, onSuccess, onCancel }: OrderLineCreateFormProps) => {
    const { create } = useOrderLines(tenantSlug);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [formData, setFormData] = useState<SalesOrderLineCreatePayload>({ sku: "", quantity: "1", unit_price: "0.00" });

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsSubmitting(true);
        setError(null);
        try {
            await create(orderId, formData);
            onSuccess();
        } catch (err: any) {
            setError(err.message || "Failed to add line.");
        } finally {
            setIsSubmitting(false);
        }
    };

    return (
        <form onSubmit={handleSubmit} className="sls-form">
            {error && <div className="sls-alert sls-alert-error">{error}</div>}
            <SalesFormField label="SKU" required>
                <input type="text" className="sls-input" required value={formData.sku} onChange={(e) => setFormData({ ...formData, sku: e.target.value })} />
            </SalesFormField>
            <div className="sls-form-row">
                <SalesFormField label="Quantity" required>
                    <input type="number" className="sls-input" required min="1" value={formData.quantity} onChange={(e) => setFormData({ ...formData, quantity: e.target.value })} />
                </SalesFormField>
                <SalesFormField label="Unit Price" required>
                    <input type="number" className="sls-input" required step="0.01" value={formData.unit_price} onChange={(e) => setFormData({ ...formData, unit_price: e.target.value })} />
                </SalesFormField>
            </div>
            <SalesFormActions submitLabel="Add Line" onCancel={onCancel} isSubmitting={isSubmitting} isDirty={formData.sku.length > 0} />
        </form>
    );
};

export default OrderLineCreateForm;