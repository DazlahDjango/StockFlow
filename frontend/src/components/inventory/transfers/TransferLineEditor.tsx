import { type FC } from "react";
import type { TransferLinePayload } from "@/types/inventory";
import { Trash2 } from "lucide-react";

interface TransferLineEditorProps {
    line: TransferLinePayload;
    onChange: (updated: TransferLinePayload) => void;
    onRemove: () => void;
    canRemove: boolean;
}

export const TransferLineEditor: FC<TransferLineEditorProps> = ({ line, onChange, onRemove, canRemove }) => {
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
                placeholder="Qty"
                value={line.quantity}
                onChange={(e) => onChange({ ...line, quantity: e.target.value })}
                required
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

export default TransferLineEditor;