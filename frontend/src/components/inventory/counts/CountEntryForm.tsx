import { type FC, useState } from "react";
import { useCounts } from "@/hooks/inventory";
import type { StockCount, StockCountEntryPayload } from "@/types/inventory";
import CountLineEditor from "./CountLineEditor";

interface CountEntryFormProps {
    tenantSlug: string;
    count: StockCount;
    onSuccess: () => void;
    onCancel: () => void;
}

export const CountEntryForm: FC<CountEntryFormProps> = ({ tenantSlug, count, onSuccess, onCancel }) => {
    const { submit, mutationLoading, mutationError } = useCounts(tenantSlug);
    const [entries, setEntries] = useState<StockCountEntryPayload[]>(
        count.lines.map(line => ({
            product: line.product,
            counted_quantity: line.counted_quantity,
            book_quantity: line.book_quantity
        }))
    );

    const handleUpdateLine = (index: number, updated: StockCountEntryPayload) => {
        const newEntries = [...entries];
        newEntries[index] = updated;
        setEntries(newEntries);
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            await submit(count.id, { entries });
            onSuccess();
        } catch {
            // Error handled by store
        }
    };

    return (
        <form className="inv-form" onSubmit={handleSubmit}>
            {mutationError && <div className="inv-alert inv-alert-danger">{mutationError.message}</div>}

            <div className="inv-form-group">
                <label className="inv-label">Physical Counts</label>
                <div className="inv-flex inv-flex-col inv-gap-2">
                    {entries.map((entry, idx) => (
                        <CountLineEditor
                            key={entry.product}
                            entry={entry}
                            onChange={(updated) => handleUpdateLine(idx, updated)}
                        />
                    ))}
                </div>
            </div>

            <div className="inv-form-actions">
                <button type="button" className="inv-btn inv-btn-secondary" onClick={onCancel} disabled={mutationLoading}>Cancel</button>
                <button type="submit" className="inv-btn inv-btn-primary" disabled={mutationLoading}>
                    {mutationLoading ? "Submitting..." : "Submit Counts"}
                </button>
            </div>
        </form>
    );
};

export default CountEntryForm;