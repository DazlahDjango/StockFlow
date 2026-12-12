// frontend/src/components/suppliers/settings/SettingsRetentionForm.tsx

import type { SupplierSettingKey } from "@/types/suppliers";

interface FormProps {
    getValue: (key: SupplierSettingKey) => unknown;
    isEnabled: (key: SupplierSettingKey) => boolean;
    onUpdate: (key: SupplierSettingKey, value: unknown, isEnabled: boolean) => void;
    isSaving?: boolean;
}

const SettingsRetentionForm = ({ getValue, isEnabled, onUpdate, isSaving }: FormProps) => {
    const handleChange = (key: SupplierSettingKey, value: string) => {
        onUpdate(key, parseInt(value, 10) || 0, isEnabled(key));
    };

    return (
        <div className="sup-form sup-settings-form">
            <div className="sup-form__row">
                <div className="sup-form__group">
                    <label>Archive Retention (Days)</label>
                    <input
                        type="number"
                        className="sup-input"
                        value={(getValue("archive_retention_days") as number) || 365}
                        onChange={(e) => handleChange("archive_retention_days", e.target.value)}
                        disabled={isSaving}
                    />
                    <span className="sup-text-sm sup-text-muted sup-mt-1">How long to keep archived suppliers before soft-deleting.</span>
                </div>
                <div className="sup-form__group">
                    <label>Audit Log Retention (Days)</label>
                    <input
                        type="number"
                        className="sup-input"
                        value={(getValue("audit_retention_days") as number) || 730}
                        onChange={(e) => handleChange("audit_retention_days", e.target.value)}
                        disabled={isSaving}
                    />
                    <span className="sup-text-sm sup-text-muted sup-mt-1">How long to keep supplier audit events.</span>
                </div>
            </div>
        </div>
    );
};

export default SettingsRetentionForm;