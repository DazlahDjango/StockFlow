import { type FC, useState } from "react";
import { useCounts } from "@/hooks/inventory";

interface CountCreateFormProps {
    tenantSlug: string;
    onSuccess: () => void;
    onCancel: () => void;
}

export const CountCreateForm: FC<CountCreateFormProps> = ({ tenantSlug, onSuccess, onCancel }) => {
    const { create, mutationLoading, mutationError } = useCounts(tenantSlug);
    const [warehouse, setWarehouse] = useState("");
    const [note, setNote] = useState("");

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            await create({
                warehouse,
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

            <div className="inv-form-group">
                <label className="inv-label">Warehouse ID</label>
                <input type="text" className="inv-input" value={warehouse} onChange={(e) => setWarehouse(e.target.value)} required placeholder="UUID" />
            </div>

            <div className="inv-form-group">
                <label className="inv-label">Note (Optional)</label>
                <textarea className="inv-input" value={note} onChange={(e) => setNote(e.target.value)} rows={2} />
            </div>

            <div className="inv-form-actions">
                <button type="button" className="inv-btn inv-btn-secondary" onClick={onCancel} disabled={mutationLoading}>Cancel</button>
                <button type="submit" className="inv-btn inv-btn-primary" disabled={mutationLoading}>
                    {mutationLoading ? "Opening..." : "Open Count Session"}
                </button>
            </div>
        </form>
    );
};

export default CountCreateForm;