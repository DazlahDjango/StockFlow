import type { AxiosInstance } from "axios";
import { ACCOUNTS_API } from "@/constants/api/accounts";
import { ACCOUNTS_STORAGE_KEYS } from "@/constants/api/accounts";
import { secureStorage } from "@/services/security/storage";

interface RefreshResult {
    access: string;
    refresh: string;
    token_type: "Bearer";
    expires_in: number;
}

let inflightRefresh: Promise<RefreshResult | null> | null = null;

const readTenantSlug = (): string | null => {
    return secureStorage.get<string>(ACCOUNTS_STORAGE_KEYS.tenantSlug, true) as unknown as string | null;
};

const readRefreshToken = async (): Promise<string | null> => {
    return secureStorage.get<string>(ACCOUNTS_STORAGE_KEYS.refreshToken, true);
};

const persistNewTokens = async (tokens: RefreshResult): Promise<void> => {
    await secureStorage.set(ACCOUNTS_STORAGE_KEYS.accessToken, tokens.access, { persistent: false, ttlSeconds: tokens.expires_in });
    await secureStorage.set(ACCOUNTS_STORAGE_KEYS.refreshToken, tokens.refresh, { persistent: true });
};

const performRefresh = async (client: AxiosInstance): Promise<RefreshResult | null> => {
    const tenantSlug = await readTenantSlug();
    const refreshToken = await readRefreshToken();
    if (!tenantSlug || !refreshToken) {
        return null;
    }
    try {
        const response = await client.post<{ success: boolean; data: { tokens: RefreshResult } }>(
            ACCOUNTS_API.tenant.refresh(tenantSlug),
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