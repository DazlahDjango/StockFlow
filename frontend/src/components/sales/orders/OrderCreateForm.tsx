// frontend/src/components/sales/orders/OrderCreateForm.tsx

import { useState } from "react";
import { Plus, Trash2 } from "lucide-react";
import { SalesFormField, SalesFormActions } from "../common";
import { useOrders } from "@/hooks/sales";
import type { SalesOrderCreatePayload, SalesOrderLineCreatePayload } from "@/types/sales";

interface OrderCreateFormProps {
    tenantSlug: string;
    onSuccess: () => void;
    onCancel: () => void;
}

export const OrderCreateForm = ({ tenantSlug, onSuccess, onCancel }: OrderCreateFormProps) => {
    const { create } = useOrders(tenantSlug);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [lines, setLines] = useState<SalesOrderLineCreatePayload[]>([{ sku: "", quantity: "1", unit_price: "0.00" }]);

    const handleAddLine = () => setLines([...lines, { sku: "", quantity: "1", unit_price: "0.00" }]);
    const handleRemoveLine = (index: number) => setLines(lines.filter((_, i) => i !== index));
    const handleLineChange = (index: number, field: keyof SalesOrderLineCreatePayload, value: string) => {
        setLines(lines.map((line, i) => (i === index ? { ...line, [field]: value } : line)));
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsSubmitting(true);
        setError(null);
        try {
            const payload: SalesOrderCreatePayload = { lines, currency: "KES" };
            await create(payload);
            onSuccess();
        } catch (err: any) {
            setError(err.message || "Failed to create order.");
        } finally {
            setIsSubmitting(false);
        }
    };

    return (
        <form onSubmit={handleSubmit} className="sls-form sls-order-form">
            {error && <div className="sls-alert sls-alert-error">{error}</div>}

            <div className="sls-form-row">
                <SalesFormField label="Customer ID">
                    <input type="text" className="sls-input" placeholder="Optional" />
                </SalesFormField>
                <SalesFormField label="Warehouse ID">
                    <input type="text" className="sls-input" placeholder="Optional" />
                </SalesFormField>
            </div>

            <div className="sls-lines-editor">
                <h4 className="sls-panel-title">Order Lines</h4>
                {lines.map((line, index) => (
                    <div key={index} className="sls-line-row sls-flex sls-gap-2 sls-items-end sls-mb-2">
                        <div className="sls-flex-1">
                            <SalesFormField label="SKU" required>
                                <input type="text" className="sls-input" required value={line.sku} onChange={(e) => handleLineChange(index, "sku", e.target.value)} />
                            </SalesFormField>
                        </div>
                        <div className="sls-w-24">
                            <SalesFormField label="Qty" required>
                                <input type="number" className="sls-input" required min="1" value={line.quantity} onChange={(e) => handleLineChange(index, "quantity", e.target.value)} />
                            </SalesFormField>
                        </div>
                        <div className="sls-w-32">
                            <SalesFormField label="Price" required>
                                <input type="number" className="sls-input" required step="0.01" value={line.unit_price} onChange={(e) => handleLineChange(index, "unit_price", e.target.value)} />
                            </SalesFormField>
                        </div>
                        <button type="button" className="sls-icon-btn sls-text-danger sls-mb-4" onClick={() => handleRemoveLine(index)} disabled={lines.length === 1}>
                            <Trash2 size={16} />
                        </button>
                    </div>
                ))}
                <button type="button" className="sls-btn sls-btn-secondary sls-btn-sm" onClick={handleAddLine}><Plus size={14} /> Add Line</button>
            </div>

            <SalesFormActions submitLabel="Create Order" onCancel={onCancel} isSubmitting={isSubmitting} isDirty={lines.length > 0} />
        </form>
    );
};

export default OrderCreateForm;