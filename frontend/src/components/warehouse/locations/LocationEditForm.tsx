import { useState } from "react";
import { X } from "lucide-react";
import { useLocation } from "@/hooks/warehouse/useLocations";
import type { Location, LocationUpdatePayload } from "@/types/warehouse";

interface LocationEditFormProps {
    slug: string;
    warehouseId: number | string;
    location: Location;
    onClose: () => void;
    onSuccess: () => void;
}

export const LocationEditForm = ({ slug, warehouseId, location, onClose, onSuccess }: LocationEditFormProps) => {
    const { update, submitting } = useLocation(slug, warehouseId, location.id);
    const [formData, setFormData] = useState<LocationUpdatePayload>({ name: location.name, code: location.code });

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
                <h2 className="war-form-title">Edit Location</h2>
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
            </div>
            <div className="war-form-footer">
                <button type="button" className="war-btn-secondary" onClick={onClose}>Cancel</button>
                <button type="submit" className="war-btn-primary" disabled={submitting}>{submitting ? "Saving..." : "Save Changes"}</button>
            </div>
        </form>
    );
};

export default LocationEditForm;