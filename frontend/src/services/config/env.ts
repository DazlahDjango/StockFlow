interface Env {
    apiBaseUrl: string;
    apiTimeoutMs: number;
    apiRetryAttempts: number;
    apiRetryBaseDelayMs: number;
    circuitBreakerThreshold: number;
    circuitBreakerCooldownMs: number;
    isDev: boolean;
    isProd: boolean;
}

const readInt = (value: string | undefined, fallback: number): number => {
    if (!value) {
        return fallback;
    }
    const parsed = Number.parseInt(value, 10);
    return Number.isFinite(parsed) && parsed > 0 ? parsed : fallback;
};

export const env: Env = {
    apiBaseUrl: import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api",
    apiTimeoutMs: readInt(import.meta.env.VITE_API_TIMEOUT_MS, 20000),
    apiRetryAttempts: readInt(import.meta.env.VITE_API_RETRY_ATTEMPTS, 2),
    apiRetryBaseDelayMs: readInt(import.meta.env.VITE_API_RETRY_BASE_DELAY_MS, 400),
    circuitBreakerThreshold: readInt(import.meta.env.VITE_CIRCUIT_BREAKER_THRESHOLD, 5),
    circuitBreakerCooldownMs: readInt(import.meta.env.VITE_CIRCUIT_BREAKER_COOLDOWN_MS, 30000),
    isDev: import.meta.env.DEV,
    isProd: import.meta.env.PROD,
};