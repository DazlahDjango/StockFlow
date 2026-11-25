import { decryptJson, encryptJson } from "./crypto";
import { localStorage } from "./localStorage";
import { sessionStorage } from "./sessionStorage";

export interface SecureStorageOptions {
    persistent?: boolean;
    ttlSeconds?: number;
}

const encode = async <T>(value: T): Promise<string> => encryptJson(value);
const decode = async <T>(value: string): Promise<T | null> => decryptJson<T>(value);

export const secureStorage = {
    async set<T>(key: string, value: T, options: SecureStorageOptions = {}): Promise<void> {
        const { persistent = false, ttlSeconds } = options;
        const encrypted = await encode(value);
        if (persistent) {
            localStorage.set(key, encrypted, ttlSeconds);
        } else {
            sessionStorage.set(key, encrypted, ttlSeconds);
        }
    },

    async get<T>(key: string, persistent = false): Promise<T | null> {
        const raw = persistent ? localStorage.get<string>(key) : sessionStorage.get<string>(key);
        if (!raw) {
            return null;
        }
        const decoded = await decode<T>(raw);
        if (decoded === null) {
            if (persistent) {
                localStorage.remove(key);
            } else {
                sessionStorage.remove(key);
            }
        }
        return decoded;
    },

    async remove(key: string, persistent = false): Promise<void> {
        if (persistent) {
            localStorage.remove(key);
        } else {
            sessionStorage.remove(key);
        }
    },

    async clear(prefix?: string, persistent = false): Promise<void> {
        if (persistent) {
            localStorage.clear(prefix);
        } else {
            sessionStorage.clear(prefix);
        }
    },

    async has(key: string, persistent = false): Promise<boolean> {
        const raw = persistent ? localStorage.get<string>(key) : sessionStorage.get<string>(key);
        return raw !== null;
    },
};