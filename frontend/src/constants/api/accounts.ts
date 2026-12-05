const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api";

export const ACCOUNTS_PUBLIC_BASE = `${API_BASE}/auth/`;

export const accountsTenantBase = (tenantSlug: string): string =>
    `${API_BASE}/t/${tenantSlug}/accounts/`;

export const ACCOUNTS_API = {
    public: {
        register: `${ACCOUNTS_PUBLIC_BASE}register/`,
        emailVerifyConfirm: `${ACCOUNTS_PUBLIC_BASE}email/verify/confirm/`,
        emailVerifyResend: `${ACCOUNTS_PUBLIC_BASE}email/verify/resend/`,
        passwordResetRequest: `${ACCOUNTS_PUBLIC_BASE}password/reset/`,
        passwordResetConfirm: `${ACCOUNTS_PUBLIC_BASE}password/reset/confirm/`,
    },
    platform: {
        login: `${ACCOUNTS_PUBLIC_BASE}login/`,
        logout: `${ACCOUNTS_PUBLIC_BASE}logout/`,
        refresh: `${ACCOUNTS_PUBLIC_BASE}refresh/`,
        mfaVerify: `${ACCOUNTS_PUBLIC_BASE}mfa/verify/`,
    },
    tenant: {
        login: (slug: string) => `${accountsTenantBase(slug)}auth/login/`,
        logout: (slug: string) => `${accountsTenantBase(slug)}auth/logout/`,
        refresh: (slug: string) => `${accountsTenantBase(slug)}auth/refresh/`,
        lockoutCheck: (slug: string) => `${accountsTenantBase(slug)}auth/lockout/check/`,

        mfaVerify: (slug: string) => `${accountsTenantBase(slug)}auth/mfa/verify/`,
        mfaEnroll: (slug: string) => `${accountsTenantBase(slug)}auth/mfa/enroll/`,
        mfaConfirm: (slug: string) => `${accountsTenantBase(slug)}auth/mfa/confirm/`,
        mfaDisable: (slug: string) => `${accountsTenantBase(slug)}auth/mfa/disable/`,
        mfaRegenerateBackupCodes: (slug: string) => `${accountsTenantBase(slug)}auth/mfa/backup-codes/regenerate/`,

        passwordChange: (slug: string) => `${accountsTenantBase(slug)}auth/password/change/`,
        adminPasswordReset: (slug: string, userId: string) => `${accountsTenantBase(slug)}users/${userId}/password/reset/`,

        invitationSend: (slug: string) => `${accountsTenantBase(slug)}invitations/send/`,
        invitationAccept: (slug: string) => `${accountsTenantBase(slug)}invitations/accept/`,
        invitationRevoke: (slug: string, invitationId: string) => `${accountsTenantBase(slug)}invitations/${invitationId}/revoke/`,

        me: (slug: string) => `${accountsTenantBase(slug)}me/`,
        meProfile: (slug: string) => `${accountsTenantBase(slug)}me/profile/`,
        meAvatar: (slug: string) => `${accountsTenantBase(slug)}me/avatar/`,
        mePreferences: (slug: string) => `${accountsTenantBase(slug)}me/preferences/`,
        mePreferencesReset: (slug: string) => `${accountsTenantBase(slug)}me/preferences/reset/`,
        meSessionsRevokeAll: (slug: string) => `${accountsTenantBase(slug)}me/sessions/revoke-all/`,

        users: (slug: string) => `${accountsTenantBase(slug)}users/`,
        userDetail: (slug: string, userId: string) => `${accountsTenantBase(slug)}users/${userId}/`,
        userActivate: (slug: string, userId: string) => `${accountsTenantBase(slug)}users/${userId}/activate/`,
        userDeactivate: (slug: string, userId: string) => `${accountsTenantBase(slug)}users/${userId}/deactivate/`,

        userSessions: (slug: string, userPk: string) => `${accountsTenantBase(slug)}users/${userPk}/sessions/`,
        userSessionDetail: (slug: string, userPk: string, sessionPk: string) => `${accountsTenantBase(slug)}users/${userPk}/sessions/${sessionPk}/`,
        userApiKeys: (slug: string, userPk: string) => `${accountsTenantBase(slug)}users/${userPk}/api-keys/`,
        userApiKeyDetail: (slug: string, userPk: string, keyPk: string) => `${accountsTenantBase(slug)}users/${userPk}/api-keys/${keyPk}/`,
        userMfaDevices: (slug: string, userPk: string) => `${accountsTenantBase(slug)}users/${userPk}/mfa/devices/`,
        userMfaDeviceDetail: (slug: string, userPk: string, devicePk: string) => `${accountsTenantBase(slug)}users/${userPk}/mfa/devices/${devicePk}/`,

        roles: (slug: string) => `${accountsTenantBase(slug)}roles/`,
        roleDetail: (slug: string, roleId: string) => `${accountsTenantBase(slug)}roles/${roleId}/`,
        permissions: (slug: string) => `${accountsTenantBase(slug)}permissions/`,
        permissionDetail: (slug: string, permissionId: string) => `${accountsTenantBase(slug)}permissions/${permissionId}/`,

        sessions: (slug: string) => `${accountsTenantBase(slug)}sessions/`,
        sessionDetail: (slug: string, sessionId: string) => `${accountsTenantBase(slug)}sessions/${sessionId}/`,

        mfaDevices: (slug: string) => `${accountsTenantBase(slug)}mfa/devices/`,
        mfaDeviceDetail: (slug: string, deviceId: string) => `${accountsTenantBase(slug)}mfa/devices/${deviceId}/`,

        apiKeys: (slug: string) => `${accountsTenantBase(slug)}api-keys/`,
        apiKeyDetail: (slug: string, keyId: string) => `${accountsTenantBase(slug)}api-keys/${keyId}/`,
    },
} as const;

export const ACCOUNTS_QUERY_KEYS = {
    me: ["accounts", "me"] as const,
    users: (slug: string) => ["accounts", slug, "users"] as const,
    user: (slug: string, userId: string) => ["accounts", slug, "users", userId] as const,
    profile: (slug: string) => ["accounts", slug, "profile"] as const,
    preferences: (slug: string) => ["accounts", slug, "preferences"] as const,
    roles: (slug: string) => ["accounts", slug, "roles"] as const,
    role: (slug: string, roleId: string) => ["accounts", slug, "roles", roleId] as const,
    permissions: (slug: string) => ["accounts", slug, "permissions"] as const,
    sessions: (slug: string) => ["accounts", slug, "sessions"] as const,
    userSessions: (slug: string, userId: string) => ["accounts", slug, "sessions", "user", userId] as const,
    mfaDevices: (slug: string) => ["accounts", slug, "mfa", "devices"] as const,
    userMfaDevices: (slug: string, userId: string) => ["accounts", slug, "mfa", "devices", "user", userId] as const,
    apiKeys: (slug: string) => ["accounts", slug, "api-keys"] as const,
    userApiKeys: (slug: string, userId: string) => ["accounts", slug, "api-keys", "user", userId] as const,
    invitations: (slug: string) => ["accounts", slug, "invitations"] as const,
} as const;

export const ACCOUNTS_STORAGE_KEYS = {
    accessToken: "stockflow.accounts.access_token",
    refreshToken: "stockflow.accounts.refresh_token",
    tenantSlug: "stockflow.accounts.tenant_slug",
    authScope: "stockflow.accounts.auth_scope",
    expiresIn: "stockflow.accounts.expires_in",
    mfaToken: "stockflow.accounts.mfa_token",
    sessionId: "stockflow.accounts.session_id",
    currentUser: "stockflow.accounts.current_user",
} as const;