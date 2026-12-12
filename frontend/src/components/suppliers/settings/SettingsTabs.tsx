// frontend/src/components/suppliers/settings/SettingsTabs.tsx

export type SettingsTabKey = "general" | "defaults" | "documents" | "bank" | "retention" | "features" | "raw";

interface SettingsTabsProps {
    activeTab: SettingsTabKey;
    onTabChange: (tab: SettingsTabKey) => void;
}

const TABS: { key: SettingsTabKey; label: string }[] = [
    { key: "general", label: "General" },
    { key: "defaults", label: "Defaults" },
    { key: "documents", label: "Documents" },
    { key: "bank", label: "Bank Policy" },
    { key: "retention", label: "Retention" },
    { key: "features", label: "Features" },
    { key: "raw", label: "Advanced (JSON)" },
];

const SettingsTabs = ({ activeTab, onTabChange }: SettingsTabsProps) => {
    return (
        <div className="sup-tabs">
            {TABS.map((tab) => (
                <button
                    key={tab.key}
                    type="button"
                    className={`sup-tab ${activeTab === tab.key ? "sup-tab--active" : ""}`}
                    onClick={() => onTabChange(tab.key)}
                >
                    {tab.label}
                </button>
            ))}
        </div>
    );
};

export default SettingsTabs;