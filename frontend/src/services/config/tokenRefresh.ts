import type { AxiosInstance } from "axios";
import { ACCOUNTS_API } from "@/constants/api/accounts";
import { ACCOUNTS_STORAGE_KEYS } from "@/constants/api/accounts";
import { secureStorage } from "@/services/security/storage";
import type { AuthScope } from "@/types/accounts";

interface RefreshResult {
    access: string;
    refresh: string;
    token_type: "Bearer";
    expires_in: number;
}

let inflightRefresh: Promise<RefreshResult | null> | null = null;

const readTenantSlug = (): Promise<string | null> =>
    secureStorage.get<string>(ACCOUNTS_STORAGE_KEYS.tenantSlug, true);

const readAuthScope = (): Promise<AuthScope | null> =>
    secureStorage.get<AuthScope>(ACCOUNTS_STORAGE_KEYS.authScope, true);

const readRefreshToken = async (): Promise<string | null> => {
    return secureStorage.get<string>(ACCOUNTS_STORAGE_KEYS.refreshToken, true);
};

const persistNewTokens = async (tokens: RefreshResult): Promise<void> => {
    await secureStorage.set(ACCOUNTS_STORAGE_KEYS.accessToken, tokens.access, { persistent: false, ttlSeconds: tokens.expires_in });
    await secureStorage.set(ACCOUNTS_STORAGE_KEYS.expiresIn, tokens.expires_in, { persistent: false });
    await secureStorage.set(ACCOUNTS_STORAGE_KEYS.refreshToken, tokens.refresh, { persistent: true });
};

const performRefresh = async (client: AxiosInstance): Promise<RefreshResult | null> => {
    const [authScope, tenantSlug, refreshToken] = await Promise.all([
        readAuthScope(),
        readTenantSlug(),
        readRefreshToken(),
    ]);
    if (!refreshToken || (authScope === "tenant" && !tenantSlug)) {
        return null;
    }
    let refreshUrl: string | null = null;
    if (authScope === "platform") {
        refreshUrl = ACCOUNTS_API.platform.refresh;
    } else if (authScope === "tenant" && tenantSlug) {
        refreshUrl = ACCOUNTS_API.tenant.refresh(tenantSlug);
    }
    if (!refreshUrl) {
        return null;
    }
    try {
        const response = await client.post<{ success: boolean; data: { tokens: RefreshResult } }>(
            refreshUrl,
            { refresh: refreshToken },
            { headers: { Authorization: undefined }, _skipAuthRefresh: true } as Record<string, unknown>,
        );
        if (!response.data?.success || !response.data.data?.tokens) {
            return null;
        }
        const tokens = response.data.data.tokens;
        await persistNewTokens(tokens);
        return tokens;
    } catch {
        return null;
    }
};

export const refreshAccessToken = async (client: AxiosInstance): Promise<RefreshResult | null> => {
    if (inflightRefresh) {
        return inflightRefresh;
    }
    inflightRefresh = performRefresh(client).finally(() => {
        inflightRefresh = null;
    });
    return inflightRefresh;
};

export const clearRefreshState = (): void => {
    inflightRefresh = null;
};