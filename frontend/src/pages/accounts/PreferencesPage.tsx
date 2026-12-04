import React, { useEffect } from "react";
import { useParams } from "react-router-dom";
import { usePreferences } from "@/hooks/accounts";
import { PreferencesView } from "@/components/accounts/preferences";
import { toast } from "sonner";

const PreferencesPage: React.FC = () => {
    const { tenantSlug = "default" } = useParams<{ tenantSlug: string }>();
    const { preferences, loading, submitting, getPreferences, updatePreferences, resetPreferences } = usePreferences();

    useEffect(() => {
        getPreferences(tenantSlug);
    }, [tenantSlug, getPreferences]);

    if (loading || !preferences) {
        return <div className="acc-p-8 acc-flex-center">Loading preferences...</div>;
    }

    const handleUpdate = async (data: any) => {
        try {
            await updatePreferences(tenantSlug, data);
            toast.success("Preferences updated.");
        } catch (err) {
            toast.error("Failed to update preferences.");
        }
    };

    const handleReset = async () => {
        try {
            await resetPreferences(tenantSlug);
            toast.success("Preferences reset to defaults.");
        } catch (err) {
            toast.error("Failed to reset preferences.");
        }
    };

    return (
        <div className="acc-page-container">
            <PreferencesView
                preferences={preferences}
                onUpdate={handleUpdate}
                onReset={handleReset}
                isUpdating={submitting}
            />
        </div>
    );
};

export default PreferencesPage;