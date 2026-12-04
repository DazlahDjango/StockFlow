import { useState } from "react";
import { Save, Code } from "lucide-react";
import { useSettings } from "@/hooks/warehouse/useSettings";
import type { WarehouseSettings } from "@/types/warehouse";

interface SettingsCustomMapFormProps {
    slug: string;
    warehouseId: number | string;
    settings: WarehouseSettings;
    onSuccess: () => void;
}

export const SettingsCustomMapForm = ({ slug, warehouseId, settings, onSuccess }: SettingsCustomMapFormProps) => {
    const { update, submitting } = useSettings(slug, warehouseId, false);
    const [customSettings, setCustomSettings] = useState(JSON.stringify(settings.custom_settings || {}, null, 2));
    const [error, setError] = useState<string | null>(null);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        try {
            const parsed = JSON.parse(customSettings);
            await update({ custom_settings: parsed });
            onSuccess();
        } catch (err: any) {
            setError("Invalid JSON format. Please check your syntax.");
        }
    };

    return (
        <form className="war-form" onSubmit={handleSubmit}>
            <div className="war-settings-section">
                <h3 className="war-settings-section-title">Custom Configuration</h3>
                <p className="war-text-secondary mb-4">Define custom keys and values for this warehouse. This data is available to API consumers and integrations.</p>

                {error && <div className="war-alert-danger">{error}</div>}

                <div className="war-input-group">
                    <label className="war-label"><Code size={14} /> Custom Settings (JSON)</label>
                    <textarea className="war-input" rows={10} value={customSettings} onChange={(e) => setCustomSettings(e.target.value)} style={{ fontFamily: "monospace" }} />
                </div>
            </div>
            <div className="war-form-footer">
                <button type="submit" className="war-btn-primary" disabled={submitting}><Save size={16} /> {submitting ? "Saving..." : "Save JSON"}</button>
            </div>
        </form>
    );
};

export default SettingsCustomMapForm;