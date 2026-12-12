// frontend/src/components/suppliers/settings/SettingsDocumentPolicyForm.tsx

import type { SupplierSettingKey } from "@/types/suppliers";

interface FormProps {
    getValue: (key: SupplierSettingKey) => unknown;
    isEnabled: (key: SupplierSettingKey) => boolean;
    onUpdate: (key: SupplierSettingKey, value: unknown, isEnabled: boolean) => void;
    isSaving?: boolean;
}

const SettingsDocumentPolicyForm = ({ getValue, isEnabled, onUpdate, isSaving }: FormProps) => {
    const handleNumberChange = (key: SupplierSettingKey, value: string) => {
        onUpdate(key, parseInt(value, 10) || 0, isEnabled(key));
    };

    return (
        <div className="sup-form sup-settings-form">
            <div className="sup-setting-row">
                <div className="sup-setting-row__info">
                    <span className="sup-setting-row__title">Require Approved Documents</span>
                    <span className="sup-setting-row__desc">Suppliers cannot be active without approved documents.</span>
                </div>
                <label className="sup-switch">
                    <input type="checkbox" checked={isEnabled("require_approved_documents")} onChange={() => onUpdate("require_approved_documents", getValue("require_approved_documents"), !isEnabled("require_approved_documents"))} disabled={isSaving} />
                    <span className="sup-switch__slider"></span>
                </label>
            </div>

            <div className="sup-form__row">
                <div className="sup-form__group">
                    <label>Expiry Warning Days</label>
                    <input
                        type="number"
                        className="sup-input"
                        value={(getValue("document_expiry_warning_days") as number) || 30}
                        onChange={(e) => handleNumberChange("document_expiry_warning_days", e.target.value)}
                        disabled={isSaving}
                    />
                    <span className="sup-text-sm sup-text-muted sup-mt-1">Warn users N days before a document expires.</span>
                </div>
                <div className="sup-form__group">
                    <label>Max Upload Size (MB)</label>
                    <input
                        type="number"
                        className="sup-input"
                        value={(getValue("document_max_size_mb") as number) || 25}
                        onChange={(e) => handleNumberChange("document_max_size_mb", e.target.value)}
                        disabled={isSaving}
                    />
                </div>
            </div>

            <div className="sup-form__group">
                <label>Allowed Extensions (Comma separated)</label>
                <input
                    type="text"
                    className="sup-input"
                    value={(getValue("document_allowed_extensions") as string[] || []).join(", ")}
                    onChange={(e) => onUpdate("document_allowed_extensions", e.target.value.split(",").map(s => s.trim()), isEnabled("document_allowed_extensions"))}
                    disabled={isSaving}
                />
            </div>
        </div>
    );
};

export default SettingsDocumentPolicyForm;