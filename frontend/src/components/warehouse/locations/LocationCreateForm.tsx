import { useState } from "react";
import { X } from "lucide-react";
import { useLocation } from "@/hooks/warehouse/useLocations";
import type { LocationCreatePayload, LocationType } from "@/types/warehouse";

interface LocationCreateFormProps {
    slug: string;
    warehouseId: number | string;
    parentId?: number | null;
    onClose: () => void;
    onSuccess: () => void;
}

export const LocationCreateForm = ({ slug, warehouseId, parentId, onClose, onSuccess }: LocationCreateFormProps) => {
    const { create, submitting } = useLocation(slug, warehouseId);
    const [formData, setFormData] = useState<LocationCreatePayload>({ name: "", location_type: "bin", parent: parentId });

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
                <h2 className="war-form-title">Create Location</h2>
                <button type="button" className="war-icon-btn" onClick={onClose}><X size={16} /></button>
            </div>
            <div className="war-form-body">
                <div className="war-input-group">
                    <label className="war-label">Name *</label>
                    <input className="war-input" required value={formData.name} onChange={(e) => setFormData({ ...formData, name: e.target.value })} placeholder="e.g. Aisle 1" />
                </div>
                <div className="war-input-group">
                    <label className="war-label">Type *</label>
                    <select className="war-select full-width" value={formData.location_type} onChange={(e) => setFormData({ ...formData, location_type: e.target.value as LocationType })}>
                        <option value="zone">Zone</option>
                        <option value="rack">Rack</option>
                        <option value="shelf">Shelf</option>
                        <option value="bin">Bin</option>
                    </select>
                </div>
            </div>
            <div className="war-form-footer">
                <button type="button" className="war-btn-secondary" onClick={onClose}>Cancel</button>
                <button type="submit" className="war-btn-primary" disabled={submitting || !formData.name}>{submitting ? "Creating..." : "Create Location"}</button>
            </div>
        </form>
    );
};

export default LocationCreateForm;