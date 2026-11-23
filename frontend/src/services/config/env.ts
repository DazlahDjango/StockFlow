const timeout = Number(
    import.meta.env.VITE_API_TIMEOUT_MS ?? 15000
);

if (!Number.isFinite(timeout) || timeout < 1000) {
    throw new Error(
        "VITE_API_TIMEOUT_MS must be at least 1000."
    );
}

const baseURL = import.meta.env.VITE_API_BASE_URL?.trim();

if (!baseURL && import.meta.env.PROD) {
    throw new Error(
        "VITE_API_BASE_URL is required in production."
    );
}

export const env = {
    appName: import.meta.env.VITE_APP_NAME || "StockFlow",
    apiBaseUrl: baseURL || "http://127.0.0.1:8000",
    apiTimeoutMs: timeout,
    apiWithCredentials:
        import.meta.env.VITE_API_WITH_CREDENTIALS === "true",
} as const;