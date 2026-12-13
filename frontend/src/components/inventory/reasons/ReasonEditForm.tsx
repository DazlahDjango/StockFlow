import { type FC, useState } from "react";
import { useReasons } from "@/hooks/inventory";
import { MOVEMENT_TYPE_OPTIONS } from "@/constants/custom/inventory";
import type { StockMovementReason, MovementType } from "@/types/inventory";

interface ReasonEditFormProps {
    tenantSlug: string;
    reason: StockMovementReason;
    onSuccess: () => void;
    onCancel: () => void;
}

export const ReasonEditForm: FC<ReasonEditFormProps> = ({ tenantSlug, reason, onSuccess, onCancel }) => {
    const { update, mutationLoading, mutationError } = useReasons(tenantSlug);
    const [label, setLabel] = useState(reason.label);
    const [movementType, setMovementType] = useState<MovementType>(reason.movement_type);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            await update(reason.id, { label, movement_type: movementType });
            onSuccess();
        } catch {
            // Error handled by store
        }
    };

    return (
        <form className="inv-form" onSubmit={handleSubmit}>
            {mutationError && <div className="inv-alert inv-alert-danger">{mutationError.message}</div>}

            <div className="inv-form-group">
                <label className="inv-label">Code (Immutable)</label>
                <input type="text" className="inv-input inv-input-disabled" value={reason.code} disabled />
            </div>
            <div className="inv-form-group">
                <label className="inv-label">Label</label>
                <input type="text" className="inv-input" value={label} onChange={(e) => setLabel(e.target.value)} required />
            </div>
            <div className="inv-form-group">
                <label className="inv-label">Movement Type</label>
                <select className="inv-input" value={movementType} onChange={(e) => setMovementType(e.target.value as MovementType)} disabled={reason.is_system}>
                    {MOVEMENT_TYPE_OPTIONS.map((opt) => (
                        <option key={opt.value} value={opt.value}>{opt.label}</option>
                    ))}
                </select>
            </div>

            <div className="inv-form-actions">
                <button type="button" className="inv-btn inv-btn-secondary" onClick={onCancel} disabled={mutationLoading}>Cancel</button>
                <button type="submit" className="inv-btn inv-btn-primary" disabled={mutationLoading}>
                    {mutationLoading ? "Saving..." : "Save Changes"}
                </button>
            </div>
        </form>
    );
};

export default ReasonEditForm;