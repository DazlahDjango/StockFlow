import { useState, useEffect } from "react";
import { X } from "lucide-react";
import { useWarehouse } from "@/hooks/warehouse/useWarehouses";
import type { Warehouse, WarehouseUpdatePayload } from "@/types/warehouse";

interface WarehouseEditFormProps {
    slug: string;
    warehouse: Warehouse;
    onClose: () => void;
    onSuccess: () => void;
}

export const WarehouseEditForm = ({ slug, warehouse, onClose, onSuccess }: WarehouseEditFormProps) => {
    const { update, submitting } = useWarehouse(slug, warehouse.id);
    const [formData, setFormData] = useState<WarehouseUpdatePayload>({ name: warehouse.name, code: warehouse.code, city: warehouse.city });

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            await update(formData);
            onSuccess();
        } catch (err) { }
    };

    return (
        <form className="war-form" onSubmit={handleSubmit}>
            <div className="war-form-header">
                <h2 className="war-form-title">Edit Warehouse</h2>
                <button type="button" className="war-icon-btn" onClick={onClose}><X size={16} /></button>
            </div>
            <div className="war-form-body">
                <div className="war-input-group">
                    <label className="war-label">Name *</label>
                    <input className="war-input" required value={formData.name} onChange={(e) => setFormData({ ...formData, name: e.target.value })} />
                </div>
                <div className="war-input-group">
                    <label className="war-label">Code</label>
                    <input className="war-input" value={formData.code} onChange={(e) => setFormData({ ...formData, code: e.target.value })} />
                </div>
                <div className="war-input-group">
                    <label className="war-label">City</label>
                    <input className="war-input" value={formData.city} onChange={(e) => setFormData({ ...formData, city: e.target.value })} />
                </div>
            </div>
            <div className="war-form-footer">
                <button type="button" className="war-btn-secondary" onClick={onClose}>Cancel</button>
                <button type="submit" className="war-btn-primary" disabled={submitting}>{submitting ? "Saving..." : "Save Changes"}</button>
            </div>
        </form>
    );
};

export default WarehouseEditForm;