import { useState } from "react";
import { RotateCcw, Settings } from "lucide-react";
import { useSettings } from "@/hooks/warehouse/useSettings";
import SettingsTabs from "./SettingsTabs";
import SettingsGeneralForm from "./SettingsGeneralForm";
import SettingsDefaultsForm from "./SettingsDefaultsForm";
import SettingsCustomMapForm from "./SettingsCustomMapForm";
import SettingsResetDialog from "./SettingsResetDialog";
import WarehouseEmptyState from "../common/WarehouseEmptyState";

interface SettingsViewProps {
    slug: string;
    warehouseId: number | string;
}

export const SettingsView = ({ slug, warehouseId }: SettingsViewProps) => {
    const { entity: settings, loading, fetch } = useSettings(slug, warehouseId);
    const [activeTab, setActiveTab] = useState("general");
    const [isResetOpen, setIsResetOpen] = useState(false);

    if (loading && !settings) {
        return <div className="war-text-center war-p-8">Loading settings...</div>;
    }

    if (!settings) {
        return <WarehouseEmptyState title="Settings not found" description="Could not load settings for this warehouse." action={<button className="war-btn-primary" onClick={fetch}>Retry</button>} />;
    }

    return (
        <div className="war-page-container">
            <div className="war-page-header">
                <div>
                    <h1 className="war-page-title">Warehouse Settings</h1>
                    <p className="war-text-secondary">Configure operational policies and defaults for this location.</p>
                </div>
                <button className="war-btn-danger" onClick={() => setIsResetOpen(true)}><RotateCcw size={16} /> Reset to Defaults</button>
            </div>

            <SettingsTabs activeTab={activeTab} onChange={setActiveTab} />

            <div className="war-settings-content">
                {activeTab === "general" && <SettingsGeneralForm slug={slug} warehouseId={warehouseId} settings={settings} onSuccess={fetch} />}
                {activeTab === "defaults" && <SettingsDefaultsForm slug={slug} warehouseId={warehouseId} settings={settings} onSuccess={fetch} />}
                {activeTab === "custom" && <SettingsCustomMapForm slug={slug} warehouseId={warehouseId} settings={settings} onSuccess={fetch} />}
            </div>

            <SettingsResetDialog
                isOpen={isResetOpen}
                slug={slug}
                warehouseId={warehouseId}
                onClose={() => setIsResetOpen(false)}
                onSuccess={() => { setIsResetOpen(false); fetch(); }}
            />
        </div>
    );
};

export default SettingsView;