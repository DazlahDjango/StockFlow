import { type FC, useState } from "react";
import { useReasons } from "@/hooks/inventory";
import { MOVEMENT_TYPE_OPTIONS } from "@/constants/custom/inventory";
import type { MovementType } from "@/types/inventory";

interface ReasonCreateFormProps {
    tenantSlug: string;
    onSuccess: () => void;
    onCancel: () => void;
}

export const ReasonCreateForm: FC<ReasonCreateFormProps> = ({ tenantSlug, onSuccess, onCancel }) => {
    const { create, mutationLoading, mutationError } = useReasons(tenantSlug);
    const [code, setCode] = useState("");
    const [label, setLabel] = useState("");
    const [movementType, setMovementType] = useState<MovementType>("adjustment_in");

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            await create({ code, label, movement_type: movementType, is_active: true });
            onSuccess();
        } catch {
            // Error handled by store
        }
    };

    return (
        <form className="inv-form" onSubmit={handleSubmit}>
            {mutationError && <div className="inv-alert inv-alert-danger">{mutationError.message}</div>}

            <div className="inv-form-group">
                <label className="inv-label">Code</label>
                <input type="text" className="inv-input" value={code} onChange={(e) => setCode(e.target.value)} required placeholder="e.g. DMG_OUT" />
            </div>
            <div className="inv-form-group">
                <label className="inv-label">Label</label>
                <input type="text" className="inv-input" value={label} onChange={(e) => setLabel(e.target.value)} required placeholder="e.g. Damaged Goods" />
            </div>
            <div className="inv-form-group">
                <label className="inv-label">Movement Type</label>
                <select className="inv-input" value={movementType} onChange={(e) => setMovementType(e.target.value as MovementType)}>
                    {MOVEMENT_TYPE_OPTIONS.map((opt) => (
                        <option key={opt.value} value={opt.value}>{opt.label}</option>
                    ))}
                </select>
            </div>

            <div className="inv-form-actions">
                <button type="button" className="inv-btn inv-btn-secondary" onClick={onCancel} disabled={mutationLoading}>Cancel</button>
                <button type="submit" className="inv-btn inv-btn-primary" disabled={mutationLoading}>
                    {mutationLoading ? "Saving..." : "Create Reason"}
                </button>
            </div>
        </form>
    );
};

export default ReasonCreateForm;