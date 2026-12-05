export const ACCOUNTS_ROUTES = {
    root: "/t/:tenantSlug/accounts",
    login: "login",
    register: "register",
    forgotPassword: "forgot-password",
    resetPassword: "reset-password",
    verifyEmail: "verify-email",
    mfaVerify: "mfa-verify",
    acceptInvitation: "accept-invitation",
    profile: "profile",
    preferences: "preferences",
    security: "security",
    mfaChallenge: "mfa-challenge",
    users: "users",
    userDetail: "users/:userId",
    roles: "roles",
    permissions: "permissions",
} as const;

export const PLATFORM_ROUTES = {
    root: "/platform",
    login: "/platform/login",
} as const;

export const accountsPaths = {
    login: (slug: string) => `/t/${slug}/accounts/${ACCOUNTS_ROUTES.login}`,
    register: (slug: string) => `/t/${slug}/accounts/${ACCOUNTS_ROUTES.register}`,
    profile: (slug: string) => `/t/${slug}/accounts/${ACCOUNTS_ROUTES.profile}`,
    preferences: (slug: string) => `/t/${slug}/accounts/${ACCOUNTS_ROUTES.preferences}`,
    security: (slug: string) => `/t/${slug}/accounts/${ACCOUNTS_ROUTES.security}`,
    users: (slug: string) => `/t/${slug}/accounts/${ACCOUNTS_ROUTES.users}`,
    userDetail: (slug: string, userId: string) => `/t/${slug}/accounts/${ACCOUNTS_ROUTES.users}/${userId}`,
    roles: (slug: string) => `/t/${slug}/accounts/${ACCOUNTS_ROUTES.roles}`,
    permissions: (slug: string) => `/t/${slug}/accounts/${ACCOUNTS_ROUTES.permissions}`,
} as const;