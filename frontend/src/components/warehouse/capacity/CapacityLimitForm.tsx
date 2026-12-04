import { useState } from "react";
import { X } from "lucide-react";
import { useCapacities } from "@/hooks/warehouse/useCapacity";
import type { Capacity } from "@/types/warehouse";

interface CapacityLimitFormProps {
    slug: string;
    warehouseId: number | string;
    capacity: Capacity;
    onClose: () => void;
    onSuccess: () => void;
}

export const CapacityLimitForm = ({ slug, warehouseId, capacity, onClose, onSuccess }: CapacityLimitFormProps) => {
    const { updateLimit, submitting } = useCapacities(slug, warehouseId, false);
    const [newLimit, setNewLimit] = useState<string>(capacity.capacity);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            await updateLimit(capacity.id, { capacity: newLimit });
            onSuccess();
        } catch (err) { }
    };

    return (
        <form className="war-form" onSubmit={handleSubmit}>
            <div className="war-form-header">
                <h2 className="war-form-title">Update Capacity Limit</h2>
                <button type="button" className="war-icon-btn" onClick={onClose}><X size={16} /></button>
            </div>
            <div className="war-form-body">
                <p className="war-text-secondary">Updating the limit for this {capacity.unit} capacity configuration.</p>
                <div className="war-input-group">
                    <label className="war-label">New Limit *</label>
                    <input type="number" step="0.0001" className="war-input" required value={newLimit} onChange={(e) => setNewLimit(e.target.value)} />
                </div>
            </div>
            <div className="war-form-footer">
                <button type="button" className="war-btn-secondary" onClick={onClose}>Cancel</button>
                <button type="submit" className="war-btn-primary" disabled={submitting || newLimit === capacity.capacity}>{submitting ? "Saving..." : "Update Limit"}</button>
            </div>
        </form>
    );
};

export default CapacityLimitForm;