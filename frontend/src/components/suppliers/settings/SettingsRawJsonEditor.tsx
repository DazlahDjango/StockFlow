// frontend/src/components/suppliers/settings/SettingsRawJsonEditor.tsx

import { useState } from "react";
import type { SupplierSetting, SupplierSettingKey } from "@/types/suppliers";
import { LuSave } from "react-icons/lu";

interface SettingsRawJsonEditorProps {
    settings: SupplierSetting[];
    onSave: (key: SupplierSettingKey, value: unknown, isEnabled: boolean) => void;
    isSaving?: boolean;
}

const SettingsRawJsonEditor = ({ settings, onSave, isSaving }: SettingsRawJsonEditorProps) => {
    const [jsonStr, setJsonStr] = useState(() => {
        const obj = settings.reduce((acc, s) => {
            acc[s.key] = { value: s.value, enabled: s.is_enabled };
            return acc;
        }, {} as Record<string, { value: unknown; enabled: boolean }>);
        return JSON.stringify(obj, null, 2);
    });
    const [error, setError] = useState<string | null>(null);

    const handleSave = () => {
        try {
            const parsed = JSON.parse(jsonStr);
            Object.entries(parsed).forEach(([key, data]) => {
                const settingData = data as { value: unknown; enabled: boolean };
                onSave(key as SupplierSettingKey, settingData.value, settingData.enabled);
            });
            setError(null);
        } catch {
            setError("Invalid JSON format");
        }
    };

    return (
        <div className="sup-metadata-editor">
            <p className="sup-text-sm sup-text-muted sup-mb-4">Advanced: Edit raw JSON values for all supplier settings. This bypasses validation checks in the UI.</p>
            <textarea
                className="sup-input sup-input--textarea sup-font-mono"
                rows={15}
                value={jsonStr}
                onChange={(e) => setJsonStr(e.target.value)}
            />
            {error && <span className="sup-text-danger sup-mt-2">{error}</span>}
            <div className="sup-mt-4">
                <button className="sup-btn sup-btn--primary" onClick={handleSave} disabled={isSaving}>
                    <LuSave size={16} /> {isSaving ? "Saving..." : "Save All Settings"}
                </button>
            </div>
        </div>
    );
};

export default SettingsRawJsonEditor;