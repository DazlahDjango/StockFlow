// frontend/src/components/sales/orders/OrderLineEditor.tsx

import { Plus, Trash2 } from "lucide-react";
import { SalesFormField } from "../common";
import type { SalesOrderLineCreatePayload } from "@/types/sales";

interface OrderLineEditorProps {
    lines: SalesOrderLineCreatePayload[];
    onChange: (lines: SalesOrderLineCreatePayload[]) => void;
}

export const OrderLineEditor = ({ lines, onChange }: OrderLineEditorProps) => {
    const handleAdd = () => onChange([...lines, { sku: "", quantity: "1", unit_price: "0.00" }]);
    const handleRemove = (index: number) => onChange(lines.filter((_, i) => i !== index));
    const handleChange = (index: number, field: keyof SalesOrderLineCreatePayload, value: string) => {
        onChange(lines.map((line, i) => (i === index ? { ...line, [field]: value } : line)));
    };

    return (
        <div className="sls-lines-editor">
            <h4 className="sls-panel-title">Order Lines</h4>
            {lines.map((line, index) => (
                <div key={index} className="sls-line-row sls-flex sls-gap-2 sls-items-end sls-mb-2">
                    <div className="sls-flex-1">
                        <SalesFormField label="SKU" required>
                            <input type="text" className="sls-input" required value={line.sku} onChange={(e) => handleChange(index, "sku", e.target.value)} />
                        </SalesFormField>
                    </div>
                    <div className="sls-w-24">
                        <SalesFormField label="Qty" required>
                            <input type="number" className="sls-input" required min="1" value={line.quantity} onChange={(e) => handleChange(index, "quantity", e.target.value)} />
                        </SalesFormField>
                    </div>
                    <div className="sls-w-32">
                        <SalesFormField label="Price" required>
                            <input type="number" className="sls-input" required step="0.01" value={line.unit_price} onChange={(e) => handleChange(index, "unit_price", e.target.value)} />
                        </SalesFormField>
                    </div>
                    <button type="button" className="sls-icon-btn sls-text-danger sls-mb-4" onClick={() => handleRemove(index)} disabled={lines.length === 1}>
                        <Trash2 size={16} />
                    </button>
                </div>
            ))}
            <button type="button" className="sls-btn sls-btn-secondary sls-btn-sm" onClick={handleAdd}><Plus size={14} /> Add Line</button>
        </div>
    );
};

export default OrderLineEditor;