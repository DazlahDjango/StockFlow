// frontend/src/components/suppliers/settings/SettingsDefaultsForm.tsx

import type { SupplierSettingKey } from "@/types/suppliers";
import { SUPPLIER_PAYMENT_OPTIONS } from "@/utils/suppliers";

interface FormProps {
    getValue: (key: SupplierSettingKey) => unknown;
    isEnabled: (key: SupplierSettingKey) => boolean;
    onUpdate: (key: SupplierSettingKey, value: unknown, isEnabled: boolean) => void;
    isSaving?: boolean;
}

const SettingsDefaultsForm = ({ getValue, isEnabled, onUpdate, isSaving }: FormProps) => {
    const handleChange = (key: SupplierSettingKey, value: string) => {
        onUpdate(key, value, isEnabled(key));
    };

    return (
        <div className="sup-form sup-settings-form">
            <div className="sup-form__row">
                <div className="sup-form__group">
                    <label>Default Currency</label>
                    <input
                        type="text"
                        maxLength={3}
                        className="sup-input"
                        value={(getValue("default_currency") as string) || ""}
                        onChange={(e) => handleChange("default_currency", e.target.value.toUpperCase())}
                        disabled={isSaving}
                    />
                </div>
                <div className="sup-form__group">
                    <label>Default Country (ISO)</label>
                    <input
                        type="text"
                        maxLength={2}
                        className="sup-input"
                        value={(getValue("default_country") as string) || ""}
                        onChange={(e) => handleChange("default_country", e.target.value.toUpperCase())}
                        disabled={isSaving}
                    />
                </div>
            </div>

            <div className="sup-form__row">
                <div className="sup-form__group">
                    <label>Default Payment Terms</label>
                    <select
                        className="sup-input"
                        value={(getValue("default_payment_term") as string) || "net_30"}
                        onChange={(e) => handleChange("default_payment_term", e.target.value)}
                        disabled={isSaving}
                    >
                        {SUPPLIER_PAYMENT_OPTIONS.map(o => <option key={o.value} value={o.value}>{o.label}</option>)}
                    </select>
                </div>
                <div className="sup-form__group">
                    <label>Default Risk Level</label>
                    <select
                        className="sup-input"
                        value={(getValue("default_risk_level") as string) || "low"}
                        onChange={(e) => handleChange("default_risk_level", e.target.value)}
                        disabled={isSaving}
                    >
                        <option value="low">Low</option>
                        <option value="medium">Medium</option>
                        <option value="high">High</option>
                        <option value="critical">Critical</option>
                    </select>
                </div>
            </div>
        </div>
    );
};

export default SettingsDefaultsForm;