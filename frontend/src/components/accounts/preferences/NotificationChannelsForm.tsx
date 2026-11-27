import React from "react";
import { useForm, Controller } from "react-hook-form";
import { LuLoader, LuMail, LuMessageSquare, LuBell, LuGlobe } from "react-icons/lu";
import type { UserPreferences, UserPreferencesUpdatePayload, NotificationChannel } from "@/types/accounts";

interface NotificationChannelsFormProps {
    preferences: UserPreferences;
    onSubmit: (data: UserPreferencesUpdatePayload) => Promise<void>;
    isLoading?: boolean;
}

const CHANNELS: { id: NotificationChannel; label: string; icon: React.ReactNode; desc: string }[] = [
    { id: "email", label: "Email", icon: <LuMail size={20} />, desc: "Receive alerts via email." },
    { id: "sms", label: "SMS", icon: <LuMessageSquare size={20} />, desc: "Receive critical alerts via text message." },
    { id: "in_app", label: "In-App", icon: <LuBell size={20} />, desc: "Show notifications inside StockFlow." },
    { id: "push", label: "Push", icon: <LuGlobe size={20} />, desc: "Browser push notifications." },
];

const NotificationChannelsForm: React.FC<NotificationChannelsFormProps> = ({ preferences, onSubmit, isLoading }) => {
    const { control, handleSubmit } = useForm<UserPreferencesUpdatePayload>({
        defaultValues: {
            enabled_channels: preferences.enabled_channels || [],
        }
    });

    return (
        <form onSubmit={handleSubmit(onSubmit)} className="acc-settings-form">
            <p className="acc-text-secondary mb-4">Choose how you want to be notified.</p>

            <Controller
                control={control}
                name="enabled_channels"
                render={({ field }) => (
                    <div className="acc-checkbox-group">
                        {CHANNELS.map(channel => (
                            <label key={channel.id} className="acc-checkbox-card">
                                <input
                                    type="checkbox"
                                    className="acc-checkbox"
                                    checked={field.value?.includes(channel.id)}
                                    onChange={(e) => {
                                        const current = field.value || [];
                                        const updated = e.target.checked
                                            ? [...current, channel.id]
                                            : current.filter(c => c !== channel.id);
                                        field.onChange(updated);
                                    }}
                                />
                                <div className="acc-checkbox-card-icon">{channel.icon}</div>
                                <div>
                                    <span className="font-medium text-[var(--sf-text)]">{channel.label}</span>
                                    <p className="acc-text-muted text-xs m-0">{channel.desc}</p>
                                </div>
                            </label>
                        ))}
                    </div>
                )}
            />

            <div className="acc-form-actions">
                <button type="submit" className="acc-btn-primary" disabled={isLoading}>
                    {isLoading ? <><LuLoader className="acc-spin" /> Saving...</> : "Save Channels"}
                </button>
            </div>
        </form>
    );
};

export default NotificationChannelsForm;