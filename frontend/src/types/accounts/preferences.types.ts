export type NotificationChannel = "email" | "sms" | "push" | "in_app";

export type NotificationCategory = "security" | "account" | "operations" | "marketing";

export type DigestFrequency = "instant" | "hourly" | "daily" | "weekly" | "never";

export interface UserPreferences {
    id: string;
    user_id: string;
    language: string;
    timezone: string;
    theme: string;
    date_format: string;
    time_format: string;
    enabled_channels: NotificationChannel[];
    enabled_categories: NotificationCategory[];
    security_alerts: boolean;
    marketing_opt_in: boolean;
    digest_frequency: DigestFrequency;
    created_at: string;
    updated_at: string;
}

export interface UserPreferencesUpdatePayload {
    language?: string;
    timezone?: string;
    theme?: string;
    date_format?: string;
    time_format?: string;
    enabled_channels?: NotificationChannel[];
    enabled_categories?: NotificationCategory[];
    security_alerts?: boolean;
    marketing_opt_in?: boolean;
    digest_frequency?: DigestFrequency;
}