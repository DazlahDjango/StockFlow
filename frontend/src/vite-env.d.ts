/// <reference types="vite/client" />

interface ImportMetaEnv {
    readonly VITE_APP_NAME: string;
    readonly VITE_APP_ENV:
    | "development"
    | "staging"
    | "production";
    readonly VITE_API_BASE_URL: string;
    readonly VITE_API_TIMEOUT_MS?: string;
    readonly VITE_API_WITH_CREDENTIALS?: string;
    readonly VITE_API_RETRY_ATTEMPTS: string;
    readonly VITE_API_RETRY_BASE_DELAY_MS: string;
    readonly VITE_CIRCUIT_BREAKER_THRESHOLD: string;
    readonly VITE_CIRCUIT_BREAKER_COOLDOWN_MS: string;
}

interface ImportMeta {
    readonly env: ImportMetaEnv;
}