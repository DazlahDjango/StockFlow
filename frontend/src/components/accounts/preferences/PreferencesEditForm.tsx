import React from "react";
import { useForm } from "react-hook-form";
import { LuLoader } from "react-icons/lu";
import type { UserPreferences, UserPreferencesUpdatePayload } from "@/types/accounts";

interface PreferencesEditFormProps {
    preferences: UserPreferences;
    onSubmit: (data: UserPreferencesUpdatePayload) => Promise<void>;
    isLoading?: boolean;
}

const PreferencesEditForm: React.FC<PreferencesEditFormProps> = ({ preferences, onSubmit, isLoading }) => {
    const { register, handleSubmit } = useForm<UserPreferencesUpdatePayload>({
        defaultValues: {
            language: preferences.language,
            timezone: preferences.timezone,
            theme: preferences.theme,
            digest_frequency: preferences.digest_frequency,
        }
    });

    return (
        <form onSubmit={handleSubmit(onSubmit)} className="acc-settings-form">
            <div className="acc-form-row">
                <div className="acc-form-group">
                    <label>Language</label>
                    <select {...register("language")} className="acc-input acc-select">
                        <option value="en">English</option>
                        <option value="es">Spanish</option>
                        <option value="fr">French</option>
                        <option value="de">German</option>
                    </select>
                </div>

                <div className="acc-form-group">
                    <label>Timezone</label>
                    <select {...register("timezone")} className="acc-input acc-select">
                        <option value="UTC">UTC</option>
                        <option value="America/New_York">Eastern Time (US & Canada)</option>
                        <option value="America/Chicago">Central Time (US & Canada)</option>
                        <option value="America/Denver">Mountain Time (US & Canada)</option>
                        <option value="America/Los_Angeles">Pacific Time (US & Canada)</option>
                        <option value="Europe/London">London</option>
                        <option value="Europe/Paris">Paris</option>
                        <option value="Africa/Nairobi">Nairobi</option>
                    </select>
                </div>
            </div>

            <div className="acc-form-group">
                <label>Theme</label>
                <select {...register("theme")} className="acc-input acc-select">
                    <option value="dark">Dark (Default)</option>
                    <option value="light">Light</option>
                    <option value="system">System</option>
                </select>
            </div>

            <div className="acc-form-group">
                <label>Email Digest Frequency</label>
                <select {...register("digest_frequency")} className="acc-input acc-select">
                    <option value="instant">Instant (As they happen)</option>
                    <option value="daily">Daily Summary</option>
                    <option value="weekly">Weekly Summary</option>
                    <option value="never">Never</option>
                </select>
            </div>

            <div className="acc-form-actions">
                <button type="submit" className="acc-btn-primary" disabled={isLoading}>
                    {isLoading ? <><LuLoader className="acc-spin" /> Saving...</> : "Save Preferences"}
                </button>
            </div>
        </form>
    );
};

export default PreferencesEditForm;