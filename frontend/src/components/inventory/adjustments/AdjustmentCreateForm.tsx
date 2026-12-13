import { type FC, useState } from "react";
import { useAdjustments, useReasons } from "@/hooks/inventory";
import type { AdjustmentLinePayload } from "@/types/inventory";
import AdjustmentLineEditor from "./AdjustmentLineEditor";
import { PlusCircle } from "lucide-react";

interface AdjustmentCreateFormProps {
    tenantSlug: string;
    onSuccess: () => void;
    onCancel: () => void;
}

export const AdjustmentCreateForm: FC<AdjustmentCreateFormProps> = ({ tenantSlug, onSuccess, onCancel }) => {
    const { create, mutationLoading, mutationError } = useAdjustments(tenantSlug);
    const { activeReasons } = useReasons(tenantSlug);
    const [warehouse, setWarehouse] = useState("");
    const [reason, setReason] = useState("");
    const [note, setNote] = useState("");
    const [lines, setLines] = useState<AdjustmentLinePayload[]>([{ product: "", quantity: "", book_quantity: "0" }]);

    const handleAddLine = () => {
        setLines([...lines, { product: "", quantity: "", book_quantity: "0" }]);
    };

    const handleUpdateLine = (index: number, updated: AdjustmentLinePayload) => {
        const newLines = [...lines];
        newLines[index] = updated;
        setLines(newLines);
    };

    const handleRemoveLine = (index: number) => {
        if (lines.length > 1) {
            setLines(lines.filter((_, i) => i !== index));
        }
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            await create({
                warehouse,
                reason,
                lines,
                note,
            });
            onSuccess();
        } catch {
            // Error handled by store
        }
    };

    return (
        <form className="inv-form" onSubmit={handleSubmit}>
            {mutationError && <div className="inv-alert inv-alert-danger">{mutationError.message}</div>}

            <div className="inv-grid-2">
                <div className="inv-form-group">
                    <label className="inv-label">Warehouse ID</label>
                    <input type="text" className="inv-input" value={warehouse} onChange={(e) => setWarehouse(e.target.value)} required placeholder="UUID" />
                </div>
                <div className="inv-form-group">
                    <label className="inv-label">Reason</label>
                    <select className="inv-input" value={reason} onChange={(e) => setReason(e.target.value)} required>
                        <option value="">Select a reason...</option>
                        {activeReasons.map(r => (
                            <option key={r.id} value={r.id}>{r.label} ({r.code})</option>
                        ))}
                    </select>
                </div>
            </div>

            <div className="inv-form-group">
                <label className="inv-label">Adjustment Lines</label>
                <div className="inv-flex inv-flex-col inv-gap-2">
                    {lines.map((line, idx) => (
                        <AdjustmentLineEditor
                            key={idx}
                            line={line}
                            onChange={(updated) => handleUpdateLine(idx, updated)}
                            onRemove={() => handleRemoveLine(idx)}
                            canRemove={lines.length > 1}
                        />
                    ))}
                </div>
                <button type="button" className="inv-btn inv-btn-ghost inv-btn-sm inv-mt-2 inv-flex inv-items-center inv-gap-1" onClick={handleAddLine}>
                    <PlusCircle size={14} /> Add Line
                </button>
            </div>

            <div className="inv-form-group">
                <label className="inv-label">Note (Optional)</label>
                <textarea className="inv-input" value={note} onChange={(e) => setNote(e.target.value)} rows={2} />
            </div>

            <div className="inv-form-actions">
                <button type="button" className="inv-btn inv-btn-secondary" onClick={onCancel} disabled={mutationLoading}>Cancel</button>
                <button type="submit" className="inv-btn inv-btn-primary" disabled={mutationLoading}>
                    {mutationLoading ? "Creating..." : "Create Adjustment"}
                </button>
            </div>
        </form>
    );
};

export default AdjustmentCreateForm;