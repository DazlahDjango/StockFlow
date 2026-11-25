interface StorageEntry<T> {
    value: T;
    expires_at: number | null;
}

const isExpired = (entry: StorageEntry<unknown>): boolean => {
    if (entry.expires_at === null) {
        return false;
    }
    return Date.now() > entry.expires_at;
};

export const sessionStorage = {
    set<T>(key: string, value: T, ttlSeconds?: number): void {
        const entry: StorageEntry<T> = {
            value,
            expires_at: ttlSeconds ? Date.now() + ttlSeconds * 1000 : null,
        };
        window.sessionStorage.setItem(key, JSON.stringify(entry));
    },

    get<T>(key: string): T | null {
        const raw = window.sessionStorage.getItem(key);
        if (!raw) {
            return null;
        }
        try {
            const entry = JSON.parse(raw) as StorageEntry<T>;
            if (isExpired(entry)) {
                window.sessionStorage.removeItem(key);
                return null;
            }
            return entry.value;
        } catch {
            return null;
        }
    },

    has(key: string): boolean {
        const raw = window.sessionStorage.getItem(key);
        if (!raw) {
            return false;
        }
        try {
            const entry = JSON.parse(raw) as StorageEntry<unknown>;
            if (isExpired(entry)) {
                window.sessionStorage.removeItem(key);
                return false;
            }
            return true;
        } catch {
            return false;
        }
    },

    remove(key: string): void {
        window.sessionStorage.removeItem(key);
    },

    clear(prefix?: string): void {
        if (!prefix) {
            window.sessionStorage.clear();
            return;
        }
        const keysToRemove: string[] = [];
        for (let i = 0; i < window.sessionStorage.length; i += 1) {
            const key = window.sessionStorage.key(i);
            if (key && key.startsWith(prefix)) {
                keysToRemove.push(key);
            }
        }
        keysToRemove.forEach((key) => window.sessionStorage.removeItem(key));
    },

    keys(prefix?: string): string[] {
        const result: string[] = [];
        for (let i = 0; i < window.sessionStorage.length; i += 1) {
            const key = window.sessionStorage.key(i);
            if (key && (!prefix || key.startsWith(prefix))) {
                result.push(key);
            }
        }
        return result;
    },
};