import type { AxiosRequestConfig, AxiosResponse } from "axios";
import { warehouseApiClient } from "@/services/config/clients";
import { ApiError, CancelledError } from "./errors";

export interface PaginationMeta {
    page?: number;
    page_size?: number;
    total_pages?: number;
    total_count?: number;
    next?: string | null;
    previous?: string | null;
    limit?: number;
    offset?: number;
    count?: number;
}

export interface PaginatedResult<T> {
    items: T[];
    pagination: PaginationMeta;
}

export interface RequestOptions {
    signal?: AbortSignal;
    headers?: Record<string, string>;
    timeout?: number;
    skipAuthRefresh?: boolean;
}

interface SuccessEnvelope<T> {
    success: true;
    data: T;
}

interface PaginatedEnvelope<T> {
    success: true;
    data: T[];
    pagination: PaginationMeta;
}

interface RawPaginatedEnvelope<T> {
    success: true;
    data: T[];
    pagination?: PaginationMeta;
}

const isSuccessEnvelope = <T>(value: unknown): value is SuccessEnvelope<T> => {
    if (!value || typeof value !== "object") return false;
    const candidate = value as { success?: unknown };
    return candidate.success === true;
};

const isPaginatedEnvelope = <T>(value: unknown): value is RawPaginatedEnvelope<T> => {
    if (!isSuccessEnvelope<unknown>(value)) return false;
    const candidate = value as { data?: unknown; pagination?: unknown };
    return Array.isArray(candidate.data);
};

const unwrap = <T>(response: AxiosResponse<unknown>): T => {
    const body = response.data;
    if (!isSuccessEnvelope<T>(body)) throw ApiError.fromResponse(response.status, body);
    return body.data;
};

const unwrapPaginated = <T>(response: AxiosResponse<unknown>): PaginatedResult<T> => {
    const body = response.data;
    if (!isPaginatedEnvelope<T>(body)) throw ApiError.fromResponse(response.status, body);
    return {
        items: body.data,
        pagination: body.pagination ?? {},
    };
};

const unwrapVoid = (response: AxiosResponse<unknown>): void => {
    const body = response.data;
    if (body === undefined || body === null || body === "") return;
    if (!isSuccessEnvelope<unknown>(body)) throw ApiError.fromResponse(response.status, body);
};

const isCancel = (error: unknown): boolean => {
    if (!error || typeof error !== "object") return false;
    const candidate = error as { code?: string; name?: string };
    return candidate.code === "ERR_CANCELED" || candidate.name === "CanceledError" || candidate.name === "AbortError";
};

const wrapError = (error: unknown): ApiError => {
    if (isCancel(error)) return new CancelledError();
    return ApiError.fromUnknown(error);
};

export class BaseService {
    protected async request<T>(config: AxiosRequestConfig, options: RequestOptions = {}): Promise<T> {
        try {
            const response = await warehouseApiClient.request<unknown>({
                ...config,
                signal: options.signal ?? config.signal,
                timeout: options.timeout ?? config.timeout,
                headers: { ...(config.headers as Record<string, string> | undefined), ...(options.headers ?? {}) },
                ...(options.skipAuthRefresh ? { skipAuthRefresh: true } : {}),
            } as AxiosRequestConfig & { skipAuthRefresh?: boolean });
            return unwrap<T>(response);
        } catch (error) {
            throw wrapError(error);
        }
    }

    protected async requestPaginated<T>(config: AxiosRequestConfig, options: RequestOptions = {}): Promise<PaginatedResult<T>> {
        try {
            const response = await warehouseApiClient.request<unknown>({
                ...config,
                signal: options.signal ?? config.signal,
                timeout: options.timeout ?? config.timeout,
                headers: { ...(config.headers as Record<string, string> | undefined), ...(options.headers ?? {}) },
                ...(options.skipAuthRefresh ? { skipAuthRefresh: true } : {}),
            } as AxiosRequestConfig & { skipAuthRefresh?: boolean });
            return unwrapPaginated<T>(response);
        } catch (error) {
            throw wrapError(error);
        }
    }

    protected async requestVoid(config: AxiosRequestConfig, options: RequestOptions = {}): Promise<void> {
        try {
            const response = await warehouseApiClient.request<unknown>({
                ...config,
                signal: options.signal ?? config.signal,
                timeout: options.timeout ?? config.timeout,
                headers: { ...(config.headers as Record<string, string> | undefined), ...(options.headers ?? {}) },
                ...(options.skipAuthRefresh ? { skipAuthRefresh: true } : {}),
            } as AxiosRequestConfig & { skipAuthRefresh?: boolean });
            unwrapVoid(response);
        } catch (error) {
            throw wrapError(error);
        }
    }
}

export const buildBaseServiceConfig = (basePath: (tenantSlug: string) => string) => ({ basePath });

export const isPaginatedResult = <T>(value: unknown): value is PaginatedResult<T> => {
    if (!value || typeof value !== "object") return false;
    const candidate = value as { items?: unknown; pagination?: unknown };
    return Array.isArray(candidate.items) && typeof candidate.pagination === "object" && candidate.pagination !== null;
};