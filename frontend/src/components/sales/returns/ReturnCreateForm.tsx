// frontend/src/components/sales/returns/ReturnCreateForm.tsx

import { useState } from "react";
import { Plus, Trash2 } from "lucide-react";
import { SalesFormField, SalesFormActions } from "../common";
import { ReturnReasonPicker } from "./ReturnReasonPicker";
import { useReturns } from "@/hooks/sales";
import type { ReturnOrderCreatePayload, ReturnOrderLineCreatePayload, ReturnReason } from "@/types/sales";

interface ReturnCreateFormProps {
    tenantSlug: string;
    orderId: string;
    onSuccess: () => void;
    onCancel: () => void;
}

export const ReturnCreateForm = ({ tenantSlug, orderId, onSuccess, onCancel }: ReturnCreateFormProps) => {
    const { create } = useReturns(tenantSlug);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [reason, setReason] = useState<ReturnReason | "">("");
    const [reasonDetails, setReasonDetails] = useState("");
    const [lines, setLines] = useState<ReturnOrderLineCreatePayload[]>([{ sku: "", quantity: "1", order_line_id: "" }]);

    const handleAddLine = () => setLines([...lines, { sku: "", quantity: "1", order_line_id: "" }]);
    const handleRemoveLine = (index: number) => setLines(lines.filter((_, i) => i !== index));
    const handleLineChange = (index: number, field: keyof ReturnOrderLineCreatePayload, value: string) => {
        setLines(lines.map((line, i) => (i === index ? { ...line, [field]: value } : line)));
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!reason) {
            setError("A reason is required.");
            return;
        }
        setIsSubmitting(true);
        setError(null);
        try {
            const payload: ReturnOrderCreatePayload = { order_id: orderId, reason: reason as ReturnReason, reason_details: reasonDetails, lines };
            await create(payload);
            onSuccess();
        } catch (err: any) {
            setError(err.message || "Failed to create return.");
        } finally {
            setIsSubmitting(false);
        }
    };

    return (
        <form onSubmit={handleSubmit} className="sls-form">
            {error && <div className="sls-alert sls-alert-error">{error}</div>}

            <ReturnReasonPicker value={reason} onChange={setReason} />

            {reason === "other" && (
                <SalesFormField label="Reason Details" required>
                    <textarea className="sls-textarea" rows={2} value={reasonDetails} onChange={(e) => setReasonDetails(e.target.value)} />
                </SalesFormField>
            )}

            <div className="sls-lines-editor sls-mt-4">
                <h4 className="sls-panel-title">Return Lines</h4>
                {lines.map((line, index) => (
                    <div key={index} className="sls-line-row sls-flex sls-gap-2 sls-items-end sls-mb-2">
                        <div className="sls-flex-1">
                            <SalesFormField label="Order Line ID" required>
                                <input type="text" className="sls-input" required value={line.order_line_id ?? ""} onChange={(e) => handleLineChange(index, "order_line_id", e.target.value)} />
                            </SalesFormField>
                        </div>
                        <div className="sls-flex-1">
                            <SalesFormField label="SKU" required>
                                <input type="text" className="sls-input" required value={line.sku} onChange={(e) => handleLineChange(index, "sku", e.target.value)} />
                            </SalesFormField>
                        </div>
                        <div className="sls-w-24">
                            <SalesFormField label="Qty" required>
                                <input type="number" className="sls-input" required min="1" step="0.001" value={line.quantity} onChange={(e) => handleLineChange(index, "quantity", e.target.value)} />
                            </SalesFormField>
                        </div>
                        <button type="button" className="sls-icon-btn sls-text-danger sls-mb-4" onClick={() => handleRemoveLine(index)} disabled={lines.length === 1}>
                            <Trash2 size={16} />
                        </button>
                    </div>
                ))}
                <button type="button" className="sls-btn sls-btn-secondary sls-btn-sm" onClick={handleAddLine}><Plus size={14} /> Add Line</button>
            </div>

            <SalesFormActions submitLabel="Create Return" onCancel={onCancel} isSubmitting={isSubmitting} isDirty={reason !== ""} />
        </form>
    );
};

export default ReturnCreateForm;