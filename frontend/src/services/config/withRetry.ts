import type { AxiosError, AxiosInstance, InternalAxiosRequestConfig } from "axios";
import { env } from "./env";
import { NON_RETRYABLE_ERROR_CODES, RETRYABLE_METHODS, RETRYABLE_STATUS } from "./constants";
import { circuitBreaker, type BreakerConfig } from "./circuitBreaker";

interface RetryOptions {
    attempts?: number;
    baseDelayMs?: number;
    maxDelayMs?: number;
}

interface RetryConfig extends InternalAxiosRequestConfig {
    retryCount?: number;
    breaker?: BreakerConfig;
}

const sleep = (ms: number): Promise<void> => new Promise((resolve) => setTimeout(resolve, ms));

const backoffDelay = (attempt: number, baseMs: number, maxMs: number): number => {
    const exponential = Math.min(maxMs, baseMs * 2 ** attempt);
    const jitter = Math.random() * exponential * 0.25;
    return exponential + jitter;
};

const shouldRetry = (error: AxiosError, config: RetryConfig, attempts: number): boolean => {
    if ((config.retryCount ?? 0) >= attempts) {
        return false;
    }
    const method = (config.method || "GET").toUpperCase();
    if (!RETRYABLE_METHODS.has(method)) {
        return false;
    }
    if (error.code && NON_RETRYABLE_ERROR_CODES.has(error.code)) {
        return false;
    }
    const status = error.response?.status;
    if (status && !RETRYABLE_STATUS.has(status)) {
        return false;
    }
    return true;
};

export const attachRetryInterceptor = (client: AxiosInstance, options: RetryOptions = {}): void => {
    const attempts = options.attempts ?? env.apiRetryAttempts;
    const baseDelayMs = options.baseDelayMs ?? env.apiRetryBaseDelayMs;
    const maxDelayMs = options.maxDelayMs ?? Math.max(8000, baseDelayMs * 8);

    client.interceptors.response.use(
        (response) => {
            const config = response.config as RetryConfig;
            if (config.breaker) {
                circuitBreaker.recordSuccess(config.breaker);
            }
            return response;
        },
        async (error: AxiosError) => {
            const config = error.config as RetryConfig | undefined;
            if (!config) {
                return Promise.reject(error);
            }
            if (config.breaker) {
                circuitBreaker.recordFailure(config.breaker);
                if (!circuitBreaker.shouldAttempt(config.breaker)) {
                    return Promise.reject(error);
                }
            }
            if (!shouldRetry(error, config, attempts)) {
                return Promise.reject(error);
            }
            config.retryCount = (config.retryCount ?? 0) + 1;
            const delay = backoffDelay(config.retryCount, baseDelayMs, maxDelayMs);
            await sleep(delay);
            return client.request(config);
        },
    );
};

export const withBreaker = (config: InternalAxiosRequestConfig, breaker: BreakerConfig): InternalAxiosRequestConfig => {
    return Object.assign(config, { breaker });
};