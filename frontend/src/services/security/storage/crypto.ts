const ALGORITHM = "AES-GCM";
const KEY_LENGTH = 256;
const IV_LENGTH = 12;
const ENCODER = new TextEncoder();
const DECODER = new TextDecoder();

let cachedKey: CryptoKey | null = null;
let keyPromise: Promise<CryptoKey> | null = null;

const toBase64 = (buffer: ArrayBuffer): string => {
    const bytes = new Uint8Array(buffer);
    let binary = "";
    for (let i = 0; i < bytes.length; i += 1) {
        binary += String.fromCharCode(bytes[i] as number);
    }
    return btoa(binary);
};

const fromBase64 = (value: string): Uint8Array => {
    const binary = atob(value);
    const bytes = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i += 1) {
        bytes[i] = binary.charCodeAt(i);
    }
    return bytes;
};

const loadOrCreateInstallKey = async (): Promise<CryptoKey> => {
    if (cachedKey) {
        return cachedKey;
    }
    if (keyPromise) {
        return keyPromise;
    }
    keyPromise = (async () => {
        const installKeyStorageKey = "stockflow.crypto.install_key";
        const stored = window.localStorage.getItem(installKeyStorageKey);
        if (stored) {
            const raw = fromBase64(stored);
            const imported = await window.crypto.subtle.importKey(
                "raw",
                raw.buffer as ArrayBuffer,
                { name: ALGORITHM, length: KEY_LENGTH },
                false,
                ["encrypt", "decrypt"],
            );
            cachedKey = imported;
            return imported;
        }
        const rawKey = window.crypto.getRandomValues(new Uint8Array(KEY_LENGTH / 8));
        const imported = await window.crypto.subtle.importKey(
            "raw",
            rawKey.buffer as ArrayBuffer,
            { name: ALGORITHM, length: KEY_LENGTH },
            false,
            ["encrypt", "decrypt"],
        );
        window.localStorage.setItem(installKeyStorageKey, toBase64(rawKey.buffer as ArrayBuffer));
        cachedKey = imported;
        return imported;
    })();
    return keyPromise;
};

export const encrypt = async (plaintext: string): Promise<string> => {
    if (!plaintext) {
        return "";
    }
    const key = await loadOrCreateInstallKey();
    const iv = window.crypto.getRandomValues(new Uint8Array(IV_LENGTH));
    const ciphertext = await window.crypto.subtle.encrypt(
        { name: ALGORITHM, iv },
        key,
        ENCODER.encode(plaintext),
    );
    return `${toBase64(iv.buffer as ArrayBuffer)}.${toBase64(ciphertext)}`;
};

export const decrypt = async (payload: string): Promise<string> => {
    if (!payload) {
        return "";
    }
    const separatorIndex = payload.indexOf(".");
    if (separatorIndex < 1) {
        throw new Error("crypto.decrypt: malformed payload");
    }
    const ivB64 = payload.slice(0, separatorIndex);
    const ciphertextB64 = payload.slice(separatorIndex + 1);
    const key = await loadOrCreateInstallKey();
    const iv = fromBase64(ivB64);
    const ciphertext = fromBase64(ciphertextB64);
    const plaintext = await window.crypto.subtle.decrypt(
        { name: ALGORITHM, iv: iv.buffer as ArrayBuffer },
        key,
        ciphertext.buffer as ArrayBuffer,
    );
    return DECODER.decode(plaintext);
};

export const encryptJson = async <T>(value: T): Promise<string> => {
    return encrypt(JSON.stringify(value));
};

export const decryptJson = async <T>(payload: string): Promise<T | null> => {
    if (!payload) {
        return null;
    }
    try {
        const raw = await decrypt(payload);
        return JSON.parse(raw) as T;
    } catch {
        return null;
    }
};

export const hashSha256 = async (value: string): Promise<string> => {
    const digest = await window.crypto.subtle.digest("SHA-256", ENCODER.encode(value));
    return toBase64(digest);
};

export const randomHex = (bytes = 16): string => {
    const raw = window.crypto.getRandomValues(new Uint8Array(bytes));
    let hex = "";
    for (let i = 0; i < raw.length; i += 1) {
        const byte = raw[i];
        if (byte === undefined) {
            continue;
        }
        hex += byte.toString(16).padStart(2, "0");
    }
    return hex;
};

export const clearCachedKey = (): void => {
    cachedKey = null;
    keyPromise = null;
};