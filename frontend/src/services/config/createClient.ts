import axios, { type AxiosInstance } from "axios";
import { env } from "./env";
import { attachInterceptors } from "./interceptors";
import { attachRetryInterceptor } from "./withRetry";

export interface CreateClientOptions {
    baseURL?: string;
    timeoutMs?: number;
    retryAttempts?: number;
    withCredentials?: boolean;
}

export const createApiClient = (options: CreateClientOptions = {}): AxiosInstance => {
    const client = axios.create({
        baseURL: options.baseURL ?? env.apiBaseUrl,
        timeout: options.timeoutMs ?? env.apiTimeoutMs,
        withCredentials: options.withCredentials ?? false,
        headers: {
            "Content-Type": "application/json",
            Accept: "application/json",
        },
    });
    attachInterceptors(client);
    attachRetryInterceptor(client, { attempts: options.retryAttempts });
    return client;
};