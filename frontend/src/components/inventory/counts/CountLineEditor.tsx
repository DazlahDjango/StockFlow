import { type FC } from "react";
import type { StockCountEntryPayload } from "@/types/inventory";

interface CountLineEditorProps {
    entry: StockCountEntryPayload;
    onChange: (updated: StockCountEntryPayload) => void;
}

export const CountLineEditor: FC<CountLineEditorProps> = ({ entry, onChange }) => {
    return (
        <div className="inv-flex inv-gap-2 inv-items-center inv-bg-surface-elevated inv-p-3 inv-rounded-md">
            <div className="inv-flex-1">
                <div className="inv-text-xs inv-text-muted inv-mb-1">Product ID</div>
                <div className="inv-font-mono inv-text-sm">{entry.product}</div>
            </div>
            <div className="inv-w-32">
                <div className="inv-text-xs inv-text-muted inv-mb-1">Book Qty</div>
                <div className="inv-font-medium">{entry.book_quantity}</div>
            </div>
            <div className="inv-w-32">
                <label className="inv-text-xs inv-text-muted inv-mb-1 inv-block">Counted Qty</label>
                <input
                    type="number"
                    step="0.0001"
                    className="inv-input"
                    value={entry.counted_quantity}
                    onChange={(e) => onChange({ ...entry, counted_quantity: e.target.value })}
                    required
                />
            </div>
        </div>
    );
};

export default CountLineEditor;