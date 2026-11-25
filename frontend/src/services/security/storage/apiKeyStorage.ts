import { sessionStorage } from "./sessionStorage";

interface CachedApiKey {
    key_id: string;
    api_key: string;
    name: string;
    prefix: string;
    scopes: string[];
    expires_at: string | null;
    cached_at: string;
}

const CACHE_KEY_PREFIX = "stockflow.accounts.api_key_cache.";

export const apiKeyStorage = {
    cache(cached: CachedApiKey): void {
        sessionStorage.set(CACHE_KEY_PREFIX + cached.key_id, cached, 3600);
    },

    get(keyId: string): CachedApiKey | null {
        return sessionStorage.get<CachedApiKey>(CACHE_KEY_PREFIX + keyId);
    },

    remove(keyId: string): void {
        sessionStorage.remove(CACHE_KEY_PREFIX + keyId);
    },

    clearAll(): void {
        sessionStorage.clear(CACHE_KEY_PREFIX);
    },
};