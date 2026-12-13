import { type FC } from "react";
import type { AdjustmentLinePayload } from "@/types/inventory";
import { Trash2 } from "lucide-react";

interface AdjustmentLineEditorProps {
    line: AdjustmentLinePayload;
    onChange: (updated: AdjustmentLinePayload) => void;
    onRemove: () => void;
    canRemove: boolean;
}

export const AdjustmentLineEditor: FC<AdjustmentLineEditorProps> = ({ line, onChange, onRemove, canRemove }) => {
    return (
        <div className="inv-flex inv-gap-2 inv-items-center">
            <input
                type="text"
                className="inv-input inv-flex-1"
                placeholder="Product ID"
                value={line.product}
                onChange={(e) => onChange({ ...line, product: e.target.value })}
                required
            />
            <input
                type="number"
                step="0.0001"
                className="inv-input inv-w-32"
                placeholder="Adjustment Qty"
                value={line.quantity}
                onChange={(e) => onChange({ ...line, quantity: e.target.value })}
                required
            />
            <input
                type="number"
                step="0.0001"
                className="inv-input inv-w-32"
                placeholder="Book Qty"
                value={line.book_quantity}
                onChange={(e) => onChange({ ...line, book_quantity: e.target.value })}
            />
            <button
                type="button"
                className="inv-btn-icon inv-text-danger"
                onClick={onRemove}
                disabled={!canRemove}
                title="Remove line"
            >
                <Trash2 size={16} />
            </button>
        </div>
    );
};

export default AdjustmentLineEditor;