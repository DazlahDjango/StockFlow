// frontend/src/components/suppliers/settings/SettingsView.tsx

import { useState } from "react";
import type { SupplierSetting, SupplierSettingKey } from "@/types/suppliers";
import SettingsTabs, { type SettingsTabKey } from "./SettingsTabs";
import SettingsGeneralForm from "./SettingsGeneralForm";
import SettingsDefaultsForm from "./SettingsDefaultsForm";
import SettingsDocumentPolicyForm from "./SettingsDocumentPolicyForm";
import SettingsBankPolicyForm from "./SettingsBankPolicyForm";
import SettingsRetentionForm from "./SettingsRetentionForm";
import SettingsFeatureFlagsForm from "./SettingsFeatureFlagsForm";
import SettingsRawJsonEditor from "./SettingsRawJsonEditor";

interface SettingsViewProps {
    settings: SupplierSetting[];
    onUpdateValue: (key: SupplierSettingKey, value: unknown, isEnabled: boolean) => void;
    isUpdating?: boolean;
}

const SettingsView = ({ settings, onUpdateValue, isUpdating }: SettingsViewProps) => {
    const [activeTab, setActiveTab] = useState<SettingsTabKey>("general");

    const getValue = (key: SupplierSettingKey) => settings.find((s) => s.key === key)?.value;
    const isEnabled = (key: SupplierSettingKey) => settings.find((s) => s.key === key)?.is_enabled ?? true;

    return (
        <div className="sup-settings">
            <SettingsTabs activeTab={activeTab} onTabChange={setActiveTab} />

            <div className="sup-settings__content">
                {activeTab === "general" && (
                    <SettingsGeneralForm
                        getValue={getValue}
                        isEnabled={isEnabled}
                        onUpdate={onUpdateValue}
                        isSaving={isUpdating}
                    />
                )}
                {activeTab === "defaults" && (
                    <SettingsDefaultsForm
                        getValue={getValue}
                        isEnabled={isEnabled}
                        onUpdate={onUpdateValue}
                        isSaving={isUpdating}
                    />
                )}
                {activeTab === "documents" && (
                    <SettingsDocumentPolicyForm
                        getValue={getValue}
                        isEnabled={isEnabled}
                        onUpdate={onUpdateValue}
                        isSaving={isUpdating}
                    />
                )}
                {activeTab === "bank" && (
                    <SettingsBankPolicyForm
                        getValue={getValue}
                        isEnabled={isEnabled}
                        onUpdate={onUpdateValue}
                        isSaving={isUpdating}
                    />
                )}
                {activeTab === "retention" && (
                    <SettingsRetentionForm
                        getValue={getValue}
                        isEnabled={isEnabled}
                        onUpdate={onUpdateValue}
                        isSaving={isUpdating}
                    />
                )}
                {activeTab === "features" && (
                    <SettingsFeatureFlagsForm
                        getValue={getValue}
                        isEnabled={isEnabled}
                        onUpdate={onUpdateValue}
                        isSaving={isUpdating}
                    />
                )}
                {activeTab === "raw" && (
                    <SettingsRawJsonEditor
                        settings={settings}
                        onSave={onUpdateValue}
                        isSaving={isUpdating}
                    />
                )}
            </div>
        </div>
    );
};

export default SettingsView;