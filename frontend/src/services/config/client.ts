import { createClient } from "./createClient";
import { env } from "./env";

export const apiClient = createClient({
    baseURL: env.apiBaseUrl,
    timeout: env.apiTimeoutMs,
    withCredentials: env.apiWithCredentials
});