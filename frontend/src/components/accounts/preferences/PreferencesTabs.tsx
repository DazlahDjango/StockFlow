import React from "react";

export type PreferenceTab = "general" | "notifications" | "security";

interface PreferencesTabsProps {
    activeTab: PreferenceTab;
    onTabChange: (tab: PreferenceTab) => void;
}

const PreferencesTabs: React.FC<PreferencesTabsProps> = ({ activeTab, onTabChange }) => {
    const tabs: { id: PreferenceTab; label: string }[] = [
        { id: "general", label: "General" },
        { id: "notifications", label: "Notifications" },
        { id: "security", label: "Security" },
    ];

    return (
        <div className="acc-tabs-nav">
            {tabs.map((tab) => (
                <button
                    key={tab.id}
                    className={`acc-tab-btn ${activeTab === tab.id ? "acc-tab-btn-active" : ""}`}
                    onClick={() => onTabChange(tab.id)}
                >
                    {tab.label}
                </button>
            ))}
        </div>
    );
};

export default PreferencesTabs;