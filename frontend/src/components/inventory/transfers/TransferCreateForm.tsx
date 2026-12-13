import { type FC, useState } from "react";
import { useTransfers } from "@/hooks/inventory";
import type { TransferLinePayload } from "@/types/inventory";
import { v4 as uuidv4 } from "uuid";
import TransferLineEditor from "./TransferLineEditor";
import { PlusCircle } from "lucide-react";

interface TransferCreateFormProps {
    tenantSlug: string;
    onSuccess: () => void;
    onCancel: () => void;
}

export const TransferCreateForm: FC<TransferCreateFormProps> = ({ tenantSlug, onSuccess, onCancel }) => {
    const { create, mutationLoading, mutationError } = useTransfers(tenantSlug);
    const [sourceWarehouse, setSourceWarehouse] = useState("");
    const [destinationWarehouse, setDestinationWarehouse] = useState("");
    const [note, setNote] = useState("");
    const [lines, setLines] = useState<TransferLinePayload[]>([{ product: "", quantity: "" }]);

    const handleAddLine = () => {
        setLines([...lines, { product: "", quantity: "" }]);
    };

    const handleUpdateLine = (index: number, updated: TransferLinePayload) => {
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
            await create(
                {
                    source_warehouse: sourceWarehouse,
                    destination_warehouse: destinationWarehouse,
                    lines,
                    note,
                },
                uuidv4()
            );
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
                    <label className="inv-label">Source Warehouse ID</label>
                    <input type="text" className="inv-input" value={sourceWarehouse} onChange={(e) => setSourceWarehouse(e.target.value)} required placeholder="UUID" />
                </div>
                <div className="inv-form-group">
                    <label className="inv-label">Destination Warehouse ID</label>
                    <input type="text" className="inv-input" value={destinationWarehouse} onChange={(e) => setDestinationWarehouse(e.target.value)} required placeholder="UUID" />
                </div>
            </div>

            <div className="inv-form-group">
                <label className="inv-label">Transfer Lines</label>
                <div className="inv-flex inv-flex-col inv-gap-2">
                    {lines.map((line, idx) => (
                        <TransferLineEditor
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
                    {mutationLoading ? "Creating..." : "Create Transfer"}
                </button>
            </div>
        </form>
    );
};

export default TransferCreateForm;