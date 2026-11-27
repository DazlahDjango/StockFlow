import React, { useState } from "react";
import type { UserPreferences, UserPreferencesUpdatePayload } from "@/types/accounts";
import PreferencesTabs, { type PreferenceTab } from "./PreferencesTabs";
import PreferencesEditForm from "./PreferencesEditForm";
import NotificationChannelsForm from "./NotificationChannelsForm";
import NotificationCategoriesForm from "./NotificationCategoriesForm";
import PreferencesResetDialog from "./PreferencesResetDialog";
import { LuRotateCcw } from "react-icons/lu";

interface PreferencesViewProps {
    preferences: UserPreferences;
    onUpdate: (data: UserPreferencesUpdatePayload) => Promise<void>;
    onReset: () => Promise<void>;
    isUpdating?: boolean;
}

const PreferencesView: React.FC<PreferencesViewProps> = ({ preferences, onUpdate, onReset, isUpdating }) => {
    const [activeTab, setActiveTab] = useState<PreferenceTab>("general");
    const [showResetDialog, setShowResetDialog] = useState(false);

    const handleReset = async () => {
        await onReset();
        setShowResetDialog(false);
    };

    return (
        <div className="acc-preferences-container">
            <div className="acc-preferences-header">
                <div>
                    <h2 className="acc-page-title">Preferences</h2>
                    <p className="acc-text-secondary">Manage your personal settings and notifications.</p>
                </div>
                <button className="acc-btn-secondary" onClick={() => setShowResetDialog(true)}>
                    <LuRotateCcw size={16} /> Reset to Defaults
                </button>
            </div>

            <PreferencesTabs activeTab={activeTab} onTabChange={setActiveTab} />

            <div className="acc-preferences-content">
                {activeTab === "general" && (
                    <PreferencesEditForm preferences={preferences} onSubmit={onUpdate} isLoading={isUpdating} />
                )}

                {activeTab === "notifications" && (
                    <div className="acc-preferences-sections">
                        <NotificationChannelsForm preferences={preferences} onSubmit={onUpdate} isLoading={isUpdating} />
                        <hr className="acc-divider" />
                        <NotificationCategoriesForm preferences={preferences} onSubmit={onUpdate} isLoading={isUpdating} />
                    </div>
                )}

                {activeTab === "security" && (
                    <div className="acc-p-8 acc-text-center acc-text-muted">
                        Security preferences (like 2FA) are managed in the Security tab.
                    </div>
                )}
            </div>

            <PreferencesResetDialog
                isOpen={showResetDialog}
                onConfirm={handleReset}
                onCancel={() => setShowResetDialog(false)}
                isLoading={isUpdating}
            />
        </div>
    );
};

export default PreferencesView;