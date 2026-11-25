import type { AxiosRequestConfig, AxiosResponse } from "axios";
import { accountsApiClient } from "@/services/config";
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

export interface BaseServiceConfig {
    basePath: (tenantSlug: string) => string;
}

const isSuccessEnvelope = <T>(value: unknown): value is SuccessEnvelope<T> => {
    if (!value || typeof value !== "object") {
        return false;
    }
    const candidate = value as { success?: unknown };
    return candidate.success === true;
};

const isPaginatedEnvelope = <T>(value: unknown): value is RawPaginatedEnvelope<T> => {
    if (!isSuccessEnvelope<unknown>(value)) {
        return false;
    }
    const candidate = value as { data?: unknown; pagination?: unknown };
    return Array.isArray(candidate.data);
};

const unwrap = <T>(response: AxiosResponse<unknown>): T => {
    const body = response.data;
    if (!isSuccessEnvelope<T>(body)) {
        throw ApiError.fromResponse(response.status, body);
    }
    return body.data;
};

const unwrapPaginated = <T>(response: AxiosResponse<unknown>): PaginatedResult<T> => {
    const body = response.data;
    if (!isPaginatedEnvelope<T>(body)) {
        throw ApiError.fromResponse(response.status, body);
    }
    return {
        items: body.data,
        pagination: body.pagination ?? {},
    };
};

const unwrapVoid = (response: AxiosResponse<unknown>): void => {
    const body = response.data;
    if (body === undefined || body === null || body === "") {
        return;
    }
    if (!isSuccessEnvelope<unknown>(body)) {
        throw ApiError.fromResponse(response.status, body);
    }
};

const buildConfig = (options: RequestOptions, method: string, data?: unknown): AxiosRequestConfig => {
    const config: AxiosRequestConfig & { skipAuthRefresh?: boolean } = {
        method,
        signal: options.signal,
        timeout: options.timeout,
        headers: options.headers,
        data,
    };
    if (options.skipAuthRefresh) {
        config.skipAuthRefresh = true;
    }
    return config;
};

const isCancel = (error: unknown): boolean => {
    if (!error || typeof error !== "object") {
        return false;
    }
    const candidate = error as { code?: string; name?: string };
    return candidate.code === "ERR_CANCELED" || candidate.name === "CanceledError" || candidate.name === "AbortError";
};

const wrapError = (error: unknown): ApiError => {
    if (isCancel(error)) {
        return new CancelledError();
    }
    return ApiError.fromUnknown(error);
};

export class BaseService<
    TResource,
    TCreate = Partial<TResource>,
    TUpdate = Partial<TResource>,
    TListParams = Record<string, unknown>,
> {
    protected readonly basePath: (tenantSlug: string) => string;

    constructor(config: BaseServiceConfig) {
        this.basePath = config.basePath;
    }

    protected buildUrl(tenantSlug: string, suffix = ""): string {
        const base = this.basePath(tenantSlug);
        if (!suffix) {
            return base;
        }
        return `${base}${suffix}`;
    }

    async list(tenantSlug: string, params?: TListParams, options: RequestOptions = {}): Promise<PaginatedResult<TResource>> {
        try {
            const response = await accountsApiClient.request<unknown>({
                url: this.buildUrl(tenantSlug),
                params,
                ...buildConfig(options, "GET"),
            });
            return unwrapPaginated<TResource>(response);
        } catch (error) {
            throw wrapError(error);
        }
    }

    async listAll(tenantSlug: string, params?: TListParams, options: RequestOptions = {}): Promise<TResource[]> {
        const accumulated: TResource[] = [];
        let cursor: string | null = null;
        let page = 1;
        const maxPages = 100;

        while (page <= maxPages) {
            const query: Record<string, unknown> = { ...(params as Record<string, unknown> | undefined) };

            // FIXED: Bracket notation for index signatures
            if (cursor) {
                query["cursor"] = cursor;
            } else {
                query["page"] = page;
            }

            const result = await this.list(tenantSlug, query as TListParams, options);
            accumulated.push(...result.items);
            if (!result.pagination.next) {
                break;
            }
            if (result.pagination.page !== undefined && result.pagination.total_pages !== undefined) {
                if (result.pagination.page >= result.pagination.total_pages) {
                    break;
                }
                page = result.pagination.page + 1;
            } else {
                cursor = result.pagination.next;
                const cursorMatch = cursor.match(/[?&]cursor=([^&]+)/);
                cursor = cursorMatch && cursorMatch[1] ? decodeURIComponent(cursorMatch[1]) : null;
                if (!cursor) {
                    break;
                }
            }
        }
        return accumulated;
    }

    async get(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<TResource> {
        try {
            const response = await accountsApiClient.request<unknown>({
                url: this.buildUrl(tenantSlug, `${id}/`),
                ...buildConfig(options, "GET"),
            });
            return unwrap<TResource>(response);
        } catch (error) {
            throw wrapError(error);
        }
    }

    async create(tenantSlug: string, payload: TCreate, options: RequestOptions = {}): Promise<TResource> {
        try {
            const response = await accountsApiClient.request<unknown>({
                url: this.buildUrl(tenantSlug),
                ...buildConfig(options, "POST", payload),
            });
            return unwrap<TResource>(response);
        } catch (error) {
            throw wrapError(error);
        }
    }

    async update(tenantSlug: string, id: string, payload: TUpdate, options: RequestOptions = {}): Promise<TResource> {
        try {
            const response = await accountsApiClient.request<unknown>({
                url: this.buildUrl(tenantSlug, `${id}/`),
                ...buildConfig(options, "PUT", payload),
            });
            return unwrap<TResource>(response);
        } catch (error) {
            throw wrapError(error);
        }
    }

    async patch(tenantSlug: string, id: string, payload: Partial<TUpdate>, options: RequestOptions = {}): Promise<TResource> {
        try {
            const response = await accountsApiClient.request<unknown>({
                url: this.buildUrl(tenantSlug, `${id}/`),
                ...buildConfig(options, "PATCH", payload),
            });
            return unwrap<TResource>(response);
        } catch (error) {
            throw wrapError(error);
        }
    }

    async delete(tenantSlug: string, id: string, options: RequestOptions = {}): Promise<void> {
        try {
            const response = await accountsApiClient.request<unknown>({
                url: this.buildUrl(tenantSlug, `${id}/`),
                ...buildConfig(options, "DELETE"),
            });
            unwrapVoid(response);
        } catch (error) {
            throw wrapError(error);
        }
    }

    protected async request<T>(config: AxiosRequestConfig, options: RequestOptions = {}): Promise<T> {
        try {
            const response = await accountsApiClient.request<unknown>({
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
            const response = await accountsApiClient.request<unknown>({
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
            const response = await accountsApiClient.request<unknown>({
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

export const buildBaseServiceConfig = (basePath: (tenantSlug: string) => string): BaseServiceConfig => ({ basePath });

export const isPaginatedResult = <T>(value: unknown): value is PaginatedResult<T> => {
    if (!value || typeof value !== "object") {
        return false;
    }
    const candidate = value as { items?: unknown; pagination?: unknown };
    return Array.isArray(candidate.items) && typeof candidate.pagination === "object" && candidate.pagination !== null;
};