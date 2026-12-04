import { useState } from "react";
import { X } from "lucide-react";
import { useWarehouse } from "@/hooks/warehouse/useWarehouses";
import type { WarehouseCreatePayload } from "@/types/warehouse";

interface WarehouseCreateFormProps {
    slug: string;
    onClose: () => void;
    onSuccess: () => void;
}

export const WarehouseCreateForm = ({ slug, onClose, onSuccess }: WarehouseCreateFormProps) => {
    const { create, submitting } = useWarehouse(slug);
    const [formData, setFormData] = useState<WarehouseCreatePayload>({ name: "", code: "", address_line_1: "", city: "", country: "" });

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            await create(formData);
            onSuccess();
        } catch (err) {
            // Error handled by hook/state
        }
    };

    return (
        <form className="war-form" onSubmit={handleSubmit}>
            <div className="war-form-header">
                <h2 className="war-form-title">Create Warehouse</h2>
                <button type="button" className="war-icon-btn" onClick={onClose}><X size={16} /></button>
            </div>
            <div className="war-form-body">
                <div className="war-input-group">
                    <label className="war-label">Name *</label>
                    <input className="war-input" required value={formData.name} onChange={(e) => setFormData({ ...formData, name: e.target.value })} placeholder="Main Distribution Center" />
                </div>
                <div className="war-input-group">
                    <label className="war-label">Code (Optional)</label>
                    <input className="war-input" value={formData.code} onChange={(e) => setFormData({ ...formData, code: e.target.value })} placeholder="WH-001" />
                </div>
                <div className="war-input-group">
                    <label className="war-label">Address Line 1</label>
                    <input className="war-input" value={formData.address_line_1} onChange={(e) => setFormData({ ...formData, address_line_1: e.target.value })} />
                </div>
                <div className="war-form-row">
                    <div className="war-input-group">
                        <label className="war-label">City</label>
                        <input className="war-input" value={formData.city} onChange={(e) => setFormData({ ...formData, city: e.target.value })} />
                    </div>
                    <div className="war-input-group">
                        <label className="war-label">Country</label>
                        <input className="war-input" maxLength={2} value={formData.country} onChange={(e) => setFormData({ ...formData, country: e.target.value })} placeholder="KE" />
                    </div>
                </div>
            </div>
            <div className="war-form-footer">
                <button type="button" className="war-btn-secondary" onClick={onClose}>Cancel</button>
                <button type="submit" className="war-btn-primary" disabled={submitting || !formData.name}>{submitting ? "Creating..." : "Create Warehouse"}</button>
            </div>
        </form>
    );
};

export default WarehouseCreateForm;