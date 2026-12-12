// frontend/src/components/suppliers/settings/SettingsFeatureFlagsForm.tsx

import type { SupplierSettingKey } from "@/types/suppliers";

interface FormProps {
    getValue: (key: SupplierSettingKey) => unknown;
    isEnabled: (key: SupplierSettingKey) => boolean;
    onUpdate: (key: SupplierSettingKey, value: unknown, isEnabled: boolean) => void;
    isSaving?: boolean;
}

const SettingsFeatureFlagsForm = ({ getValue, isEnabled, onUpdate, isSaving }: FormProps) => {
    const handleToggle = (key: SupplierSettingKey) => {
        onUpdate(key, getValue(key), !isEnabled(key));
    };

    return (
        <div className="sup-form sup-settings-form">
            <div className="sup-setting-row">
                <div className="sup-setting-row__info">
                    <span className="sup-setting-row__title">Enable Supplier Portal</span>
                    <span className="sup-setting-row__desc">Allow suppliers to log in and update their own profile and documents.</span>
                </div>
                <label className="sup-switch">
                    <input type="checkbox" checked={isEnabled("enable_supplier_portal")} onChange={() => handleToggle("enable_supplier_portal")} disabled={isSaving} />
                    <span className="sup-switch__slider"></span>
                </label>
            </div>

            <div className="sup-setting-row">
                <div className="sup-setting-row__info">
                    <span className="sup-setting-row__title">Enable Risk Scoring</span>
                    <span className="sup-setting-row__desc">Automatically score suppliers based on performance and compliance.</span>
                </div>
                <label className="sup-switch">
                    <input type="checkbox" checked={isEnabled("enable_risk_scoring")} onChange={() => handleToggle("enable_risk_scoring")} disabled={isSaving} />
                    <span className="sup-switch__slider"></span>
                </label>
            </div>

            <div className="sup-setting-row">
                <div className="sup-setting-row__info">
                    <span className="sup-setting-row__title">Enable Performance Tracking</span>
                    <span className="sup-setting-row__desc">Track on-time delivery, fill rates, and defect rates.</span>
                </div>
                <label className="sup-switch">
                    <input type="checkbox" checked={isEnabled("enable_performance_tracking")} onChange={() => handleToggle("enable_performance_tracking")} disabled={isSaving} />
                    <span className="sup-switch__slider"></span>
                </label>
            </div>
        </div>
    );
};

export default SettingsFeatureFlagsForm;