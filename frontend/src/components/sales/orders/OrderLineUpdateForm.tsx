// frontend/src/components/sales/orders/OrderLineUpdateForm.tsx

import { useState } from "react";
import { SalesFormField, SalesFormActions } from "../common";
import { useOrderLines } from "@/hooks/sales";
import type { SalesOrderLine, SalesOrderLineUpdatePayload } from "@/types/sales";

interface OrderLineUpdateFormProps {
    tenantSlug: string;
    line: SalesOrderLine;
    onSuccess: () => void;
    onCancel: () => void;
}

export const OrderLineUpdateForm = ({ tenantSlug, line, onSuccess, onCancel }: OrderLineUpdateFormProps) => {
    const { update } = useOrderLines(tenantSlug);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [isDirty, setIsDirty] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [formData, setFormData] = useState<SalesOrderLineUpdatePayload>({
        quantity: line.quantity_ordered,
        unit_price: line.unit_price,
        discount_percent: line.discount_percent,
        tax_rate: line.tax_rate,
        notes: line.notes,
    });

    const handleChange = (field: keyof SalesOrderLineUpdatePayload, value: string) => {
        setFormData((prev) => ({ ...prev, [field]: value }));
        setIsDirty(true);
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsSubmitting(true);
        setError(null);
        try {
            await update(line.id, formData);
            onSuccess();
        } catch (err: any) {
            setError(err.message || "Failed to update line.");
        } finally {
            setIsSubmitting(false);
        }
    };

    return (
        <form onSubmit={handleSubmit} className="sls-form">
            {error && <div className="sls-alert sls-alert-error">{error}</div>}
            <div className="sls-form-row">
                <SalesFormField label="Quantity" required>
                    <input type="number" className="sls-input" required min="1" value={formData.quantity} onChange={(e) => handleChange("quantity", e.target.value)} />
                </SalesFormField>
                <SalesFormField label="Unit Price" required>
                    <input type="number" className="sls-input" required step="0.01" value={formData.unit_price} onChange={(e) => handleChange("unit_price", e.target.value)} />
                </SalesFormField>
            </div>
            <div className="sls-form-row">
                <SalesFormField label="Discount %">
                    <input type="number" className="sls-input" min="0" step="0.1" value={formData.discount_percent} onChange={(e) => handleChange("discount_percent", e.target.value)} />
                </SalesFormField>
                <SalesFormField label="Tax Rate %">
                    <input type="number" className="sls-input" min="0" step="0.1" value={formData.tax_rate} onChange={(e) => handleChange("tax_rate", e.target.value)} />
                </SalesFormField>
            </div>
            <SalesFormField label="Notes">
                <textarea className="sls-textarea" rows={2} value={formData.notes} onChange={(e) => handleChange("notes", e.target.value)} />
            </SalesFormField>
            <SalesFormActions submitLabel="Update Line" onCancel={onCancel} isSubmitting={isSubmitting} isDirty={isDirty} />
        </form>
    );
};

export default OrderLineUpdateForm;