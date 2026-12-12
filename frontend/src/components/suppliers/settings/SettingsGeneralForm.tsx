// frontend/src/components/suppliers/settings/SettingsGeneralForm.tsx

import type { SupplierSettingKey } from "@/types/suppliers";

interface FormProps {
    getValue: (key: SupplierSettingKey) => unknown;
    isEnabled: (key: SupplierSettingKey) => boolean;
    onUpdate: (key: SupplierSettingKey, value: unknown, isEnabled: boolean) => void;
    isSaving?: boolean;
}

const SettingsGeneralForm = ({ getValue, isEnabled, onUpdate, isSaving }: FormProps) => {
    const handleToggle = (key: SupplierSettingKey) => {
        onUpdate(key, getValue(key), !isEnabled(key));
    };

    const handleTextChange = (key: SupplierSettingKey, value: string) => {
        onUpdate(key, value, isEnabled(key));
    };

    return (
        <div className="sup-form sup-settings-form">
            <div className="sup-setting-row">
                <div className="sup-setting-row__info">
                    <span className="sup-setting-row__title">Require Supplier Code</span>
                    <span className="sup-setting-row__desc">Force users to input a unique supplier code.</span>
                </div>
                <label className="sup-switch">
                    <input type="checkbox" checked={isEnabled("require_code")} onChange={() => handleToggle("require_code")} disabled={isSaving} />
                    <span className="sup-switch__slider"></span>
                </label>
            </div>

            <div className="sup-setting-row">
                <div className="sup-setting-row__info">
                    <span className="sup-setting-row__title">Auto-Generate Supplier Code</span>
                    <span className="sup-setting-row__desc">Automatically create a code if left blank.</span>
                </div>
                <label className="sup-switch">
                    <input type="checkbox" checked={isEnabled("auto_generate_code")} onChange={() => handleToggle("auto_generate_code")} disabled={isSaving} />
                    <span className="sup-switch__slider"></span>
                </label>
            </div>

            <div className="sup-form__row">
                <div className="sup-form__group">
                    <label>Supplier Code Prefix</label>
                    <input
                        type="text"
                        className="sup-input"
                        value={(getValue("code_prefix") as string) || ""}
                        onChange={(e) => handleTextChange("code_prefix", e.target.value)}
                        disabled={isSaving || !isEnabled("require_code")}
                    />
                </div>
                <div className="sup-form__group">
                    <label>Code Sequence Padding</label>
                    <input
                        type="number"
                        className="sup-input"
                        value={(getValue("code_sequence_padding") as number) || 5}
                        onChange={(e) => handleTextChange("code_sequence_padding", e.target.value)}
                        disabled={isSaving || !isEnabled("require_code")}
                    />
                </div>
            </div>

            <div className="sup-setting-row">
                <div className="sup-setting-row__info">
                    <span className="sup-setting-row__title">Require Primary Contact</span>
                    <span className="sup-setting-row__desc">A supplier must have at least one primary contact.</span>
                </div>
                <label className="sup-switch">
                    <input type="checkbox" checked={isEnabled("require_primary_contact")} onChange={() => handleToggle("require_primary_contact")} disabled={isSaving} />
                    <span className="sup-switch__slider"></span>
                </label>
            </div>
        </div>
    );
};

export default SettingsGeneralForm;