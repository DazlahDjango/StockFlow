// frontend/src/components/sales/returns/ReturnEditLinesForm.tsx

import { useState } from "react";
import { Plus, Trash2 } from "lucide-react";
import { SalesFormField, SalesFormActions } from "../common";
import { useReturns } from "@/hooks/sales";
import type { ReturnOrderLineCreatePayload, ReturnOrderUpdateLinesPayload } from "@/types/sales";

interface ReturnEditLinesFormProps {
    tenantSlug: string;
    returnId: string;
    initialLines: ReturnOrderLineCreatePayload[];
    onSuccess: () => void;
    onCancel: () => void;
}

export const ReturnEditLinesForm = ({ tenantSlug, returnId, initialLines, onSuccess, onCancel }: ReturnEditLinesFormProps) => {
    const { updateLines } = useReturns(tenantSlug);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [lines, setLines] = useState<ReturnOrderLineCreatePayload[]>(initialLines);

    const handleAddLine = () => setLines([...lines, { sku: "", quantity: "1", order_line_id: "" }]);
    const handleRemoveLine = (index: number) => setLines(lines.filter((_, i) => i !== index));
    const handleLineChange = (index: number, field: keyof ReturnOrderLineCreatePayload, value: string) => {
        setLines(lines.map((line, i) => (i === index ? { ...line, [field]: value } : line)));
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setIsSubmitting(true);
        try {
            const payload: ReturnOrderUpdateLinesPayload = { lines };
            await updateLines(returnId, payload);
            onSuccess();
        } catch (error) {
            console.error(error);
        } finally {
            setIsSubmitting(false);
        }
    };

    return (
        <form onSubmit={handleSubmit} className="sls-form">
            <div className="sls-lines-editor">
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
            <SalesFormActions submitLabel="Save Lines" onCancel={onCancel} isSubmitting={isSubmitting} isDirty={true} />
        </form>
    );
};

export default ReturnEditLinesForm;