import { useState } from "react";
import { X, Box } from "lucide-react";
import { useCapacities } from "@/hooks/warehouse/useCapacity";
import type { CapacityUnit, CapacityCreatePayload } from "@/types/warehouse";

interface CapacityCreateFormProps {
    slug: string;
    warehouseId: number | string;
    onClose: () => void;
    onSuccess: () => void;
}

export const CapacityCreateForm = ({ slug, warehouseId, onClose, onSuccess }: CapacityCreateFormProps) => {
    const { create, submitting } = useCapacities(slug, warehouseId, false);
    const [formData, setFormData] = useState<CapacityCreatePayload>({ capacity: "", unit: "unit" });

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            await create(formData);
            onSuccess();
        } catch (err) { }
    };

    return (
        <form className="war-form" onSubmit={handleSubmit}>
            <div className="war-form-header">
                <div className="war-flex-row gap-2">
                    <Box size={20} className="war-text-primary" />
                    <h2 className="war-form-title">Add Capacity Limit</h2>
                </div>
                <button type="button" className="war-icon-btn" onClick={onClose}><X size={16} /></button>
            </div>
            <div className="war-form-body">
                <div className="war-input-group">
                    <label className="war-label">Capacity Limit *</label>
                    <input type="number" step="0.0001" className="war-input" required value={formData.capacity} onChange={(e) => setFormData({ ...formData, capacity: e.target.value })} placeholder="1000" />
                </div>
                <div className="war-input-group">
                    <label className="war-label">Unit *</label>
                    <select className="war-select full-width" value={formData.unit} onChange={(e) => setFormData({ ...formData, unit: e.target.value as CapacityUnit })}>
                        <option value="unit">Units</option>
                        <option value="volume">Volume (m³)</option>
                        <option value="weight">Weight (kg)</option>
                        <option value="pallet">Pallets</option>
                        <option value="custom">Custom</option>
                    </select>
                </div>
                {formData.unit === "custom" && (
                    <div className="war-input-group">
                        <label className="war-label">Custom Unit Label *</label>
                        <input className="war-input" required value={formData.custom_unit || ""} onChange={(e) => setFormData({ ...formData, custom_unit: e.target.value })} placeholder="e.g. Crates" />
                    </div>
                )}
                <div className="war-input-group">
                    <label className="war-label">Location ID (Optional)</label>
                    <input
                        type="number"
                        className="war-input"
                        value={formData.location || ""}
                        onChange={(e) => setFormData({ ...formData, location: e.target.value ? Number(e.target.value) : null })}
                        placeholder="Apply to a specific location ID"
                    />
                </div>
            </div>
            <div className="war-form-footer">
                <button type="button" className="war-btn-secondary" onClick={onClose}>Cancel</button>
                <button type="submit" className="war-btn-primary" disabled={submitting || !formData.capacity}>{submitting ? "Creating..." : "Create Limit"}</button>
            </div>
        </form>
    );
};

export default CapacityCreateForm;