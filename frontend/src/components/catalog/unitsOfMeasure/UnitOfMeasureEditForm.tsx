// frontend/src/components/catalog/unitsOfMeasure/UnitOfMeasureEditForm.tsx

import { useState, useEffect } from "react";
import type { UnitOfMeasure, UnitOfMeasureUpdatePayload } from "@/types/catalog";
import { useUnitOfMeasure } from "@/hooks/catalog";
import { Loader2 } from "lucide-react";

export interface UnitOfMeasureEditFormProps {
    tenantSlug: string;
    uom: UnitOfMeasure;
    onSuccess: () => void;
    onCancel: () => void;
}

export const UnitOfMeasureEditForm = ({ tenantSlug, uom, onSuccess, onCancel }: UnitOfMeasureEditFormProps) => {
    const { update, updating, error, clearError } = useUnitOfMeasure(tenantSlug);

    const [formData, setFormData] = useState<UnitOfMeasureUpdatePayload>({
        name: uom.name,
        code: uom.code,
        symbol: uom.symbol,
        uom_type: uom.uom_type,
        status: uom.status,
    });

    useEffect(() => {
        clearError();
    }, [clearError]);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            await update(uom.id, formData);
            onSuccess();
        } catch (err) {
            // Handled by middleware
        }
    };

    return (
        <form className="cat-form" onSubmit={handleSubmit}>
            {error && (
                <div className="cat-form-error-banner">
                    {error.message || "Failed to update unit of measure."}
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
                    <label className="cat-label">Status</label>
                    <select
                        className="cat-input cat-select"
                        value={formData.status}
                        onChange={(e) => setFormData({ ...formData, status: e.target.value as any })}
                    >
                        <option value="active">Active</option>
                        <option value="draft">Draft</option>
                        <option value="inactive">Inactive</option>
                    </select>
                </div>
            </div>

            <div className="cat-form-actions">
                <button type="button" className="cat-btn cat-btn-secondary" onClick={onCancel} disabled={updating}>
                    Cancel
                </button>
                <button type="submit" className="cat-btn cat-btn-primary" disabled={updating}>
                    {updating ? <Loader2 size={16} className="cat-spin" /> : "Save Changes"}
                </button>
            </div>
        </form>
    );
};

export default UnitOfMeasureEditForm;