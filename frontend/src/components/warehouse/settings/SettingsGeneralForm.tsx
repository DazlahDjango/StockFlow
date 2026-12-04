import { useState, useEffect } from "react";
import { Save } from "lucide-react";
import { useSettings } from "@/hooks/warehouse/useSettings";
import type { WarehouseSettings, SettingsUpdatePayload, LocationCapacityEnforcement, LocationCodeStrategy } from "@/types/warehouse";

interface SettingsGeneralFormProps {
    slug: string;
    warehouseId: number | string;
    settings: WarehouseSettings;
    onSuccess: () => void;
}

export const SettingsGeneralForm = ({ slug, warehouseId, settings, onSuccess }: SettingsGeneralFormProps) => {
    const { update, submitting } = useSettings(slug, warehouseId, false);
    const [formData, setFormData] = useState<SettingsUpdatePayload>({
        allow_negative_stock: settings.allow_negative_stock,
        require_location_on_movement: settings.require_location_on_movement,
        require_bin_on_movement: settings.require_bin_on_movement,
        require_assignment_for_operations: settings.require_assignment_for_operations,
        location_capacity_enforcement: settings.location_capacity_enforcement,
        location_code_strategy: settings.location_code_strategy,
    });

    const handleToggle = (key: keyof SettingsUpdatePayload) => {
        setFormData(prev => ({ ...prev, [key]: !prev[key as keyof typeof prev] }));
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
                <h3 className="war-settings-section-title">Inventory Policies</h3>
                <div className="war-toggle-row">
                    <div>
                        <div className="war-label">Allow Negative Stock</div>
                        <div className="war-text-muted text-sm">Permit stock levels to drop below zero during movements.</div>
                    </div>
                    <button type="button" className={`war-switch ${formData.allow_negative_stock ? "active" : ""}`} onClick={() => handleToggle("allow_negative_stock")}>
                        <div className="war-switch-thumb" />
                    </button>
                </div>
                <div className="war-toggle-row">
                    <div>
                        <div className="war-label">Require Location on Movement</div>
                        <div className="war-text-muted text-sm">Force users to select a specific bin/shelf for operations.</div>
                    </div>
                    <button type="button" className={`war-switch ${formData.require_location_on_movement ? "active" : ""}`} onClick={() => handleToggle("require_location_on_movement")}>
                        <div className="war-switch-thumb" />
                    </button>
                </div>
                <div className="war-toggle-row">
                    <div>
                        <div className="war-label">Require Staff Assignment</div>
                        <div className="war-text-muted text-sm">Users must be assigned to this warehouse to perform operations.</div>
                    </div>
                    <button type="button" className={`war-switch ${formData.require_assignment_for_operations ? "active" : ""}`} onClick={() => handleToggle("require_assignment_for_operations")}>
                        <div className="war-switch-thumb" />
                    </button>
                </div>
            </div>

            <div className="war-settings-section">
                <h3 className="war-settings-section-title">Capacity & Codes</h3>
                <div className="war-input-group">
                    <label className="war-label">Location Capacity Enforcement</label>
                    <select className="war-select full-width" value={formData.location_capacity_enforcement} onChange={(e) => setFormData({ ...formData, location_capacity_enforcement: e.target.value as LocationCapacityEnforcement })}>
                        <option value="disabled">Disabled - Do not enforce limits</option>
                        <option value="warn">Warn - Show warning but allow operation</option>
                        <option value="block">Block - Prevent operation if capacity exceeded</option>
                    </select>
                </div>
                <div className="war-input-group">
                    <label className="war-label">Location Code Strategy</label>
                    <select className="war-select full-width" value={formData.location_code_strategy} onChange={(e) => setFormData({ ...formData, location_code_strategy: e.target.value as LocationCodeStrategy })}>
                        <option value="auto_hierarchical">Auto Hierarchical (e.g. RACK-1-BIN-2)</option>
                        <option value="auto_sequential">Auto Sequential (e.g. LOC-0001)</option>
                        <option value="manual">Manual Entry</option>
                    </select>
                </div>
            </div>

            <div className="war-form-footer">
                <button type="submit" className="war-btn-primary" disabled={submitting}><Save size={16} /> {submitting ? "Saving..." : "Save Settings"}</button>
            </div>
        </form>
    );
};

export default SettingsGeneralForm;