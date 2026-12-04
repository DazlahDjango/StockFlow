import { useState } from "react";
import { Save, MapPin } from "lucide-react";
import { useSettings } from "@/hooks/warehouse/useSettings";
import type { WarehouseSettings, SettingsUpdatePayload } from "@/types/warehouse";

interface SettingsDefaultsFormProps {
    slug: string;
    warehouseId: number | string;
    settings: WarehouseSettings;
    onSuccess: () => void;
}

export const SettingsDefaultsForm = ({ slug, warehouseId, settings, onSuccess }: SettingsDefaultsFormProps) => {
    const { update, submitting } = useSettings(slug, warehouseId, false);
    const [formData, setFormData] = useState<SettingsUpdatePayload>({
        default_receiving_location: settings.default_receiving_location,
        default_dispatch_location: settings.default_dispatch_location,
        default_returns_location: settings.default_returns_location,
        default_quarantine_location: settings.default_quarantine_location,
    });

    const handleChange = (key: keyof SettingsUpdatePayload, value: string) => {
        setFormData(prev => ({ ...prev, [key]: value ? Number(value) : null }));
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            await update(formData);
            onSuccess();
        } catch (err) { }
    };

    return (
        <form className="war-form" onSubmit={handleSubmit}>
            <div className="war-settings-section">
                <h3 className="war-settings-section-title">Default Locations</h3>
                <p className="war-text-secondary mb-4">Assign default locations for automated stock movements. Enter the Location ID.</p>

                <div className="war-input-group">
                    <label className="war-label"><MapPin size={14} /> Default Receiving Location ID</label>
                    <input type="number" className="war-input" value={formData.default_receiving_location || ""} onChange={(e) => handleChange("default_receiving_location", e.target.value)} placeholder="e.g. 5" />
                </div>
                <div className="war-input-group">
                    <label className="war-label"><MapPin size={14} /> Default Dispatch Location ID</label>
                    <input type="number" className="war-input" value={formData.default_dispatch_location || ""} onChange={(e) => handleChange("default_dispatch_location", e.target.value)} placeholder="e.g. 6" />
                </div>
                <div className="war-input-group">
                    <label className="war-label"><MapPin size={14} /> Default Returns Location ID</label>
                    <input type="number" className="war-input" value={formData.default_returns_location || ""} onChange={(e) => handleChange("default_returns_location", e.target.value)} placeholder="e.g. 7" />
                </div>
                <div className="war-input-group">
                    <label className="war-label"><MapPin size={14} /> Default Quarantine Location ID</label>
                    <input type="number" className="war-input" value={formData.default_quarantine_location || ""} onChange={(e) => handleChange("default_quarantine_location", e.target.value)} placeholder="e.g. 8" />
                </div>
            </div>
            <div className="war-form-footer">
                <button type="submit" className="war-btn-primary" disabled={submitting}><Save size={16} /> {submitting ? "Saving..." : "Save Defaults"}</button>
            </div>
        </form>
    );
};

export default SettingsDefaultsForm;