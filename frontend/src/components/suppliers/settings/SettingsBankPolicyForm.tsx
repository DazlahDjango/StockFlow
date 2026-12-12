// frontend/src/components/suppliers/settings/SettingsBankPolicyForm.tsx

import type { SupplierSettingKey } from "@/types/suppliers";

interface FormProps {
    getValue: (key: SupplierSettingKey) => unknown;
    isEnabled: (key: SupplierSettingKey) => boolean;
    onUpdate: (key: SupplierSettingKey, value: unknown, isEnabled: boolean) => void;
    isSaving?: boolean;
}

const SettingsBankPolicyForm = ({ getValue, isEnabled, onUpdate, isSaving }: FormProps) => {
    const handleToggle = (key: SupplierSettingKey) => {
        onUpdate(key, getValue(key), !isEnabled(key));
    };

    return (
        <div className="sup-form sup-settings-form">
            <div className="sup-setting-row">
                <div className="sup-setting-row__info">
                    <span className="sup-setting-row__title">Require Bank Verification</span>
                    <span className="sup-setting-row__desc">Bank accounts must be explicitly verified before payments can be made.</span>
                </div>
                <label className="sup-switch">
                    <input type="checkbox" checked={isEnabled("bank_account_requires_verification")} onChange={() => handleToggle("bank_account_requires_verification")} disabled={isSaving} />
                    <span className="sup-switch__slider"></span>
                </label>
            </div>

            <div className="sup-setting-row">
                <div className="sup-setting-row__info">
                    <span className="sup-setting-row__title">Block Procurement for Blocked Suppliers</span>
                    <span className="sup-setting-row__desc">Prevent raising purchase orders for suppliers marked as blocked.</span>
                </div>
                <label className="sup-switch">
                    <input type="checkbox" checked={isEnabled("blocked_suppliers_block_procurement")} onChange={() => handleToggle("blocked_suppliers_block_procurement")} disabled={isSaving} />
                    <span className="sup-switch__slider"></span>
                </label>
            </div>
        </div>
    );
};

export default SettingsBankPolicyForm;