// frontend/src/services/suppliers/base.service.ts

import type { AxiosRequestConfig } from "axios";
import { suppliersApiClient } from "@/services/config";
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
    pages?: number;
}

export interface PaginatedResult<T> {
    items: T[];
    pagination: PaginationMeta;
}

export interface RequestOptions {
    signal?: AbortSignal;
    headers?: Record<string, string>;
    timeout?: number;
}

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
            const response = await suppliersApiClient.request<unknown>({
                ...config,
                signal: options.signal ?? config.signal,
                timeout: options.timeout ?? config.timeout,
                headers: { ...(config.headers as Record<string, string> | undefined), ...(options.headers ?? {}) },
            });
            const body = response.data as { data?: T };
            return body.data as T;
        } catch (error) {
            throw wrapError(error);
        }
    }

    protected async requestPaginated<T>(config: AxiosRequestConfig, options: RequestOptions = {}): Promise<PaginatedResult<T>> {
        try {
            const response = await suppliersApiClient.request<unknown>({
                ...config,
                signal: options.signal ?? config.signal,
                timeout: options.timeout ?? config.timeout,
                headers: { ...(config.headers as Record<string, string> | undefined), ...(options.headers ?? {}) },
            });
            const body = response.data as { results?: T[]; count?: number; page?: number; page_size?: number; pages?: number; next?: string | null; previous?: string | null };
            return {
                items: body.results ?? [],
                pagination: {
                    count: body.count,
                    page: body.page,
                    page_size: body.page_size,
                    pages: body.pages,
                    next: body.next,
                    previous: body.previous,
                },
            };
        } catch (error) {
            throw wrapError(error);
        }
    }

    protected async requestVoid(config: AxiosRequestConfig, options: RequestOptions = {}): Promise<void> {
        try {
            await suppliersApiClient.request<unknown>({
                ...config,
                signal: options.signal ?? config.signal,
                timeout: options.timeout ?? config.timeout,
                headers: { ...(config.headers as Record<string, string> | undefined), ...(options.headers ?? {}) },
            });
        } catch (error) {
            throw wrapError(error);
        }
    }
}