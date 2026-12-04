interface SettingsTabsProps {
    activeTab: string;
    onChange: (tab: string) => void;
}

export const SettingsTabs = ({ activeTab, onChange }: SettingsTabsProps) => {
    const tabs = [
        { id: "general", label: "General Policies" },
        { id: "defaults", label: "Default Locations" },
        { id: "custom", label: "Custom Data" },
    ];

    return (
        <div className="war-tabs">
            {tabs.map(tab => (
                <button
                    key={tab.id}
                    className={`war-tab ${activeTab === tab.id ? "active" : ""}`}
                    onClick={() => onChange(tab.id)}
                >
                    {tab.label}
                </button>
            ))}
        </div>
    );
};

export default SettingsTabs;