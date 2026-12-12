import { Plus, Trash2, GripVertical } from "lucide-react";
import type { GoodsReceiptLineInput, PurchaseOrderLine } from "@/types/procurement";
import { formatDecimal } from "@/utils/procurement";

interface GoodsReceiptLineEditorProps {
    lines: GoodsReceiptLineInput[];
    orderLines: PurchaseOrderLine[];
    onChange: (lines: GoodsReceiptLineInput[]) => void;
    disabled?: boolean;
    error?: string | null;
}

const emptyLine = (orderLine: PurchaseOrderLine, position: number): GoodsReceiptLineInput => ({
    purchase_order_line: orderLine.id,
    product: orderLine.product,
    product_sku: orderLine.product_sku,
    product_name: orderLine.product_name,
    unit_of_measure: orderLine.unit_of_measure,
    quantity: orderLine.outstanding_quantity ?? "0.0000",
    position,
    notes: "",
});

export const GoodsReceiptLineEditor = ({ lines, orderLines, onChange, disabled = false, error }: GoodsReceiptLineEditorProps) => {
    const updateLine = (index: number, patch: Partial<GoodsReceiptLineInput>) => {
        onChange(lines.map((line, i) => (i === index ? { ...line, ...patch } : line)));
    };

    const addLine = (orderLineId: string) => {
        const orderLine = orderLines.find((line) => line.id === orderLineId);
        if (!orderLine) {
            return;
        }
        if (lines.some((line) => line.purchase_order_line === orderLineId)) {
            return;
        }
        onChange([...lines, emptyLine(orderLine, lines.length + 1)]);
    };

    const removeLine = (index: number) => {
        onChange(lines.filter((_, i) => i !== index).map((line, i) => ({ ...line, position: i + 1 })));
    };

    const moveLine = (index: number, direction: -1 | 1) => {
        const target = index + direction;
        if (target < 0 || target >= lines.length) {
            return;
        }
        const next = [...lines];
        const [moved] = next.splice(index, 1);
        if (!moved) {
            return;
        }
        next.splice(target, 0, moved);
        onChange(next.map((line, i) => ({ ...line, position: i + 1 })));
    };

    const availableOrderLines = orderLines.filter((line) => !lines.some((receiptLine) => receiptLine.purchase_order_line === line.id));

    return (
        <div className="proc-line-editor">
            <div className="proc-line-editor__header">
                <h4 className="proc-line-editor__title">Receipt lines</h4>
                {availableOrderLines.length > 0 ? (
                    <select className="proc-select" value="" onChange={(event) => { if (event.target.value) { addLine(event.target.value); } }} disabled={disabled}>
                        <option value="">Add line from order…</option>
                        {availableOrderLines.map((line) => (
                            <option key={line.id} value={line.id}>
                                {line.product_name} (outstanding: {line.outstanding_quantity})
                            </option>
                        ))}
                    </select>
                ) : (
                    <span className="proc-line-editor__hint">
                        <Plus size={14} /> All order lines accounted for
                    </span>
                )}
            </div>
            {error ? <p className="proc-line-editor__error">{error}</p> : null}
            <table className="proc-line-editor__table">
                <thead>
                    <tr>
                        <th className="proc-line-editor__th" />
                        <th className="proc-line-editor__th">Product</th>
                        <th className="proc-line-editor__th">SKU</th>
                        <th className="proc-line-editor__th proc-line-editor__th--right">Ordered</th>
                        <th className="proc-line-editor__th proc-line-editor__th--right">Receiving</th>
                        <th className="proc-line-editor__th" />
                    </tr>
                </thead>
                <tbody>
                    {lines.length === 0 ? (
                        <tr>
                            <td colSpan={6} className="proc-line-editor__empty">No receipt lines yet. Add a line from the purchase order.</td>
                        </tr>
                    ) : (
                        lines.map((line, index) => {
                            const orderLine = orderLines.find((ol) => ol.id === line.purchase_order_line);
                            return (
                                <tr key={`${line.id ?? "new"}-${index}`} className="proc-line-editor__row">
                                    <td className="proc-line-editor__td">
                                        <button type="button" className="proc-line-editor__move" onClick={() => moveLine(index, -1)} disabled={disabled || index === 0} aria-label="Move up">
                                            <GripVertical size={12} />
                                        </button>
                                    </td>
                                    <td className="proc-line-editor__td">{line.product_name}</td>
                                    <td className="proc-line-editor__td">{line.product_sku}</td>
                                    <td className="proc-line-editor__td proc-line-editor__td--right">{orderLine?.quantity ?? "—"}</td>
                                    <td className="proc-line-editor__td proc-line-editor__td--right">
                                        <input type="number" min="0" step="0.0001" className="proc-input proc-input--right" value={line.quantity} onChange={(event) => updateLine(index, { quantity: event.target.value })} disabled={disabled} />
                                    </td>
                                    <td className="proc-line-editor__td">
                                        <button type="button" className="proc-line-editor__remove" onClick={() => removeLine(index)} disabled={disabled} aria-label="Remove line">
                                            <Trash2 size={14} />
                                        </button>
                                    </td>
                                </tr>
                            );
                        })
                    )}
                </tbody>
                <tfoot>
                    <tr>
                        <td colSpan={4} className="proc-line-editor__total-label">Total receiving</td>
                        <td className="proc-line-editor__td proc-line-editor__td--right">
                            <span className="proc-line-editor__total">
                                {formatDecimal(lines.reduce((acc, line) => acc + Number(line.quantity || 0), 0), 4)}
                            </span>
                        </td>
                        <td />
                    </tr>
                </tfoot>
            </table>
        </div>
    );
};

export default GoodsReceiptLineEditor;