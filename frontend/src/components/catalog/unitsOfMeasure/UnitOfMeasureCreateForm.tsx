// frontend/src/components/catalog/unitsOfMeasure/UnitOfMeasureCreateForm.tsx

import { useState } from "react";
import type { UnitOfMeasureCreatePayload } from "@/types/catalog";
import { useUnitOfMeasure } from "@/hooks/catalog";
import { Loader2 } from "lucide-react";

export interface UnitOfMeasureCreateFormProps {
    tenantSlug: string;
    onSuccess: () => void;
    onCancel: () => void;
}

export const UnitOfMeasureCreateForm = ({ tenantSlug, onSuccess, onCancel }: UnitOfMeasureCreateFormProps) => {
    const { create, creating, error, clearError } = useUnitOfMeasure(tenantSlug);

    const [formData, setFormData] = useState<UnitOfMeasureCreatePayload>({
        name: "",
        code: "",
        symbol: "",
        uom_type: "count",
        status: "active",
    });

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        clearError();
        try {
            await create(formData);
            onSuccess();
        } catch (err) {
            // Handled by middleware
        }
    };

    return (
        <form className="cat-form" onSubmit={handleSubmit}>
            {error && (
                <div className="cat-form-error-banner">
                    {error.message || "Failed to create unit of measure."}
                </div>
            )}

            <div className="cat-form-row">
                <div className="cat-form-group" style={{ flex: 1 }}>
                    <label className="cat-label">Name *</label>
                    <input
                        type="text"
                        className="cat-input"
                        value={formData.name}
                        onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                        placeholder="e.g. Kilogram"
                        required
                    />
                </div>
                <div className="cat-form-group" style={{ width: "120px" }}>
                    <label className="cat-label">Code *</label>
                    <input
                        type="text"
                        className="cat-input"
                        value={formData.code}
                        onChange={(e) => setFormData({ ...formData, code: e.target.value })}
                        placeholder="KG"
                        required
                    />
                </div>
            </div>

            <div className="cat-form-row">
                <div className="cat-form-group" style={{ flex: 1 }}>
                    <label className="cat-label">Type *</label>
                    <select
                        className="cat-input cat-select"
                        value={formData.uom_type}
                        onChange={(e) => setFormData({ ...formData, uom_type: e.target.value as any })}
                        required
                    >
                        <option value="count">Count</option>
                        <option value="weight">Weight</option>
                        <option value="volume">Volume</option>
                        <option value="length">Length</option>
                        <option value="area">Area</option>
                        <option value="time">Time</option>
                        <option value="packaging">Packaging</option>
                    </select>
                </div>
                <div className="cat-form-group" style={{ width: "120px" }}>
                    <label className="cat-label">Symbol</label>
                    <input
                        type="text"
                        className="cat-input"
                        value={formData.symbol}
                        onChange={(e) => setFormData({ ...formData, symbol: e.target.value })}
                        placeholder="kg"
                    />
                </div>
            </div>

            <div className="cat-form-actions">
                <button type="button" className="cat-btn cat-btn-secondary" onClick={onCancel} disabled={creating}>
                    Cancel
                </button>
                <button type="submit" className="cat-btn cat-btn-primary" disabled={creating}>
                    {creating ? <Loader2 size={16} className="cat-spin" /> : "Create UoM"}
                </button>
            </div>
        </form>
    );
};

export default UnitOfMeasureCreateForm;