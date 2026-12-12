import { useMemo } from "react";
import { Plus, Trash2, GripVertical } from "lucide-react";
import type { PurchaseRequestLineInput } from "@/types/procurement";
import { computePurchaseRequestLineTotal, formatDecimal } from "@/utils/procurement";

interface PurchaseRequestLineEditorProps {
    lines: PurchaseRequestLineInput[];
    onChange: (lines: PurchaseRequestLineInput[]) => void;
    disabled?: boolean;
    error?: string | null;
}

const emptyLine = (position: number): PurchaseRequestLineInput => ({
    product: null,
    product_sku: "",
    product_name: "",
    unit_of_measure: "",
    quantity: "1.0000",
    estimated_unit_price: "0.0000",
    position,
    notes: "",
});

export const PurchaseRequestLineEditor = ({ lines, onChange, disabled = false, error }: PurchaseRequestLineEditorProps) => {
    const totals = useMemo(() => {
        return lines.reduce((acc, line) => acc + Number(computePurchaseRequestLineTotal(line.quantity, line.estimated_unit_price ?? 0)), 0);
    }, [lines]);

    const updateLine = (index: number, patch: Partial<PurchaseRequestLineInput>) => {
        const next = lines.map((line, i) => (i === index ? { ...line, ...patch } : line));
        onChange(next);
    };

    const addLine = () => {
        onChange([...lines, emptyLine(lines.length + 1)]);
    };

    const removeLine = (index: number) => {
        const next = lines.filter((_, i) => i !== index).map((line, i) => ({ ...line, position: i + 1 }));
        onChange(next);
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

    return (
        <div className="proc-line-editor">
            <div className="proc-line-editor__header">
                <h4 className="proc-line-editor__title">Line items</h4>
                <button type="button" className="proc-btn proc-btn--ghost" onClick={addLine} disabled={disabled}>
                    <Plus size={14} /> Add line
                </button>
            </div>
            {error ? <p className="proc-line-editor__error">{error}</p> : null}
            <table className="proc-line-editor__table">
                <thead>
                    <tr>
                        <th className="proc-line-editor__th" />
                        <th className="proc-line-editor__th">Product</th>
                        <th className="proc-line-editor__th">SKU</th>
                        <th className="proc-line-editor__th proc-line-editor__th--right">Quantity</th>
                        <th className="proc-line-editor__th proc-line-editor__th--right">Unit price</th>
                        <th className="proc-line-editor__th proc-line-editor__th--right">Line total</th>
                        <th className="proc-line-editor__th" />
                    </tr>
                </thead>
                <tbody>
                    {lines.length === 0 ? (
                        <tr>
                            <td colSpan={7} className="proc-line-editor__empty">No lines yet. Add at least one line.</td>
                        </tr>
                    ) : (
                        lines.map((line, index) => (
                            <tr key={`${line.id ?? "new"}-${index}`} className="proc-line-editor__row">
                                <td className="proc-line-editor__td">
                                    <button type="button" className="proc-line-editor__move" onClick={() => moveLine(index, -1)} disabled={disabled || index === 0} aria-label="Move up">
                                        <GripVertical size={12} />
                                    </button>
                                </td>
                                <td className="proc-line-editor__td">
                                    <input
                                        type="text"
                                        className="proc-input"
                                        value={line.product_name}
                                        onChange={(event) => updateLine(index, { product_name: event.target.value })}
                                        placeholder="Product name"
                                        disabled={disabled}
                                    />
                                </td>
                                <td className="proc-line-editor__td">
                                    <input
                                        type="text"
                                        className="proc-input"
                                        value={line.product_sku ?? ""}
                                        onChange={(event) => updateLine(index, { product_sku: event.target.value })}
                                        placeholder="SKU"
                                        disabled={disabled}
                                    />
                                </td>
                                <td className="proc-line-editor__td proc-line-editor__td--right">
                                    <input
                                        type="number"
                                        min="0"
                                        step="0.0001"
                                        className="proc-input proc-input--right"
                                        value={line.quantity}
                                        onChange={(event) => updateLine(index, { quantity: event.target.value })}
                                        disabled={disabled}
                                    />
                                </td>
                                <td className="proc-line-editor__td proc-line-editor__td--right">
                                    <input
                                        type="number"
                                        min="0"
                                        step="0.0001"
                                        className="proc-input proc-input--right"
                                        value={line.estimated_unit_price ?? "0.0000"}
                                        onChange={(event) => updateLine(index, { estimated_unit_price: event.target.value })}
                                        disabled={disabled}
                                    />
                                </td>
                                <td className="proc-line-editor__td proc-line-editor__td--right">
                                    <span className="proc-line-editor__total">{formatDecimal(computePurchaseRequestLineTotal(line.quantity, line.estimated_unit_price ?? 0), 4)}</span>
                                </td>
                                <td className="proc-line-editor__td">
                                    <button type="button" className="proc-line-editor__remove" onClick={() => removeLine(index)} disabled={disabled} aria-label="Remove line">
                                        <Trash2 size={14} />
                                    </button>
                                </td>
                            </tr>
                        ))
                    )}
                </tbody>
                <tfoot>
                    <tr>
                        <td colSpan={5} className="proc-line-editor__total-label">Estimated total</td>
                        <td className="proc-line-editor__td proc-line-editor__td--right">
                            <span className="proc-line-editor__total">{formatDecimal(totals, 4)}</span>
                        </td>
                        <td />
                    </tr>
                </tfoot>
            </table>
        </div>
    );
};

export default PurchaseRequestLineEditor;