import type { AxiosError, AxiosInstance, InternalAxiosRequestConfig } from "axios";
import { ACCOUNTS_API, ACCOUNTS_STORAGE_KEYS } from "@/constants/api/accounts";
import { secureStorage } from "@/services/security/storage";
import { randomHex } from "@/services/security/storage";
import { AUTH_PATH_SUFFIXES, HTTP_HEADERS, PUBLIC_PATH_PREFIXES } from "./constants";
import { refreshAccessToken } from "./tokenRefresh";

interface ExtendedConfig extends InternalAxiosRequestConfig {
    skipAuthRefresh?: boolean;
    requestId?: string;
    authSkipped?: boolean;
    retried?: boolean;
}

const isPublicPath = (url: string): boolean => {
    return PUBLIC_PATH_PREFIXES.some((prefix) => url.endsWith(prefix));
};

const isAuthPath = (url: string, suffix: string): boolean => url.endsWith(suffix);

const attachRequestId = (config: ExtendedConfig): void => {
    if (!config.requestId) {
        config.requestId = randomHex(8);
    }
    config.headers.set(HTTP_HEADERS.requestId, config.requestId);
    config.headers.set(HTTP_HEADERS.requestTimestamp, new Date().toISOString());
};

const attachAuthHeader = async (config: ExtendedConfig): Promise<void> => {
    if (config.authSkipped) {
        return;
    }
    if (isPublicPath(config.url || "")) {
        return;
    }
    if (
        isAuthPath(config.url || "", AUTH_PATH_SUFFIXES.login) ||
        isAuthPath(config.url || "", AUTH_PATH_SUFFIXES.mfaVerify) ||
        isAuthPath(config.url || "", AUTH_PATH_SUFFIXES.refresh)
    ) {
        config.headers.delete(HTTP_HEADERS.authorization);
        config.authSkipped = true;
        return;
    }
    const accessToken = await secureStorage.get<string>(ACCOUNTS_STORAGE_KEYS.accessToken, false);
    if (accessToken) {
        config.headers.set(HTTP_HEADERS.authorization, `Bearer ${accessToken}`);
    }
};

const normalizeError = (error: AxiosError): AxiosError => {
    return error;
};

export const attachInterceptors = (client: AxiosInstance): void => {
    client.interceptors.request.use(async (config) => {
        const extended = config as ExtendedConfig;
        extended.headers.set(HTTP_HEADERS.accept, "application/json");
        attachRequestId(extended);
        await attachAuthHeader(extended);
        return extended;
    });

    client.interceptors.response.use(
        (response) => response,
        async (error: AxiosError) => {
            const config = error.config as ExtendedConfig | undefined;
            if (!config) {
                return Promise.reject(normalizeError(error));
            }
            if (error.response?.status !== 401) {
                return Promise.reject(normalizeError(error));
            }
            if (config.skipAuthRefresh || config.authSkipped || isPublicPath(config.url || "")) {
                return Promise.reject(normalizeError(error));
            }
            if (isAuthPath(config.url || "", AUTH_PATH_SUFFIXES.refresh)) {
                return Promise.reject(normalizeError(error));
            }
            if (config.retried) {
                return Promise.reject(normalizeError(error));
            }
            config.retried = true;
            const newTokens = await refreshAccessToken(client);
            if (!newTokens) {
                return Promise.reject(normalizeError(error));
            }
            config.headers.set(HTTP_HEADERS.authorization, `Bearer ${newTokens.access}`);
            return client.request(config);
        },
    );
};