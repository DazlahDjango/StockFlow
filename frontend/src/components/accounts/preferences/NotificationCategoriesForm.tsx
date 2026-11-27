import React from "react";
import { useForm, Controller } from "react-hook-form";
import { LuLoader, LuShield, LuUser, LuBox, LuMegaphone } from "react-icons/lu";
import type { UserPreferences, UserPreferencesUpdatePayload, NotificationCategory } from "@/types/accounts";

interface NotificationCategoriesFormProps {
    preferences: UserPreferences;
    onSubmit: (data: UserPreferencesUpdatePayload) => Promise<void>;
    isLoading?: boolean;
}

const CATEGORIES: { id: NotificationCategory; label: string; icon: React.ReactNode; desc: string }[] = [
    { id: "security", label: "Security", icon: <LuShield size={20} />, desc: "Login attempts, password changes, MFA updates." },
    { id: "account", label: "Account", icon: <LuUser size={20} />, desc: "Profile updates, billing, and subscription changes." },
    { id: "operations", label: "Operations", icon: <LuBox size={20} />, desc: "Low stock alerts, purchase orders, stock transfers." },
    { id: "marketing", label: "Marketing", icon: <LuMegaphone size={20} />, desc: "Product news, tips, and feature updates." },
];

const NotificationCategoriesForm: React.FC<NotificationCategoriesFormProps> = ({ preferences, onSubmit, isLoading }) => {
    const { control, handleSubmit } = useForm<UserPreferencesUpdatePayload>({
        defaultValues: {
            enabled_categories: preferences.enabled_categories || [],
        }
    });

    return (
        <form onSubmit={handleSubmit(onSubmit)} className="acc-settings-form">
            <p className="acc-text-secondary mb-4">Choose what types of notifications you receive.</p>

            <Controller
                control={control}
                name="enabled_categories"
                render={({ field }) => (
                    <div className="acc-checkbox-group">
                        {CATEGORIES.map(category => (
                            <label key={category.id} className="acc-checkbox-card">
                                <input
                                    type="checkbox"
                                    className="acc-checkbox"
                                    checked={field.value?.includes(category.id)}
                                    onChange={(e) => {
                                        const current = field.value || [];
                                        const updated = e.target.checked
                                            ? [...current, category.id]
                                            : current.filter(c => c !== category.id);
                                        field.onChange(updated);
                                    }}
                                />
                                <div className="acc-checkbox-card-icon">{category.icon}</div>
                                <div>
                                    <span className="font-medium text-[var(--sf-text)]">{category.label}</span>
                                    <p className="acc-text-muted text-xs m-0">{category.desc}</p>
                                </div>
                            </label>
                        ))}
                    </div>
                )}
            />

            <div className="acc-form-actions">
                <button type="submit" className="acc-btn-primary" disabled={isLoading}>
                    {isLoading ? <><LuLoader className="acc-spin" /> Saving...</> : "Save Categories"}
                </button>
            </div>
        </form>
    );
};

export default NotificationCategoriesForm;