import { type AxiosRequestConfig, type AxiosResponse } from "axios";
import { tenantsApiClient } from "../config";
import { tenantScopedBase } from "../../constants/api/tenants";
import { ApiError, CancelledError } from "./errors";

export type ApiEnvelope<T> = { data: T };

export const unwrap = <T>(response: AxiosResponse<ApiEnvelope<T>>): T => {
    const body: unknown = response.data;
    if (body && typeof body === "object" && "success" in body && body.success === false) {
        throw ApiError.fromResponse(response.status, body);
    }
    return response.data.data;
};

const isCancelled = (error: unknown): boolean => {
    if (!error || typeof error !== "object") {
        return false;
    }
    const candidate = error as { code?: unknown; name?: unknown };
    return candidate.code === "ERR_CANCELED" || candidate.name === "CanceledError" || candidate.name === "AbortError";
};

export const tenantRequest = async <T>(config: AxiosRequestConfig): Promise<T> => {
    try {
        const response = await tenantsApiClient.request<ApiEnvelope<T>>(config);
        return unwrap(response);
    } catch (error) {
        if (isCancelled(error)) {
            throw new CancelledError();
        }
        throw ApiError.fromUnknown(error);
    }
};

export const scopedPath = (slug: string, path: string): string => `${tenantScopedBase(slug)}${path}`;