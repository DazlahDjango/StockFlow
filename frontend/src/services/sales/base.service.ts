// frontend/src/services/sales/base.service.ts

import type { AxiosRequestConfig, AxiosResponse } from "axios";
import { salesApiClient } from "@/services/config/clients";
import { SalesApiError, SalesCancelledError } from "./errors";

export interface SalesPaginationMeta {
    page?: number;
    page_size?: number;
    total_pages?: number;
    total_count?: number;
    next?: string | null;
    previous?: string | null;
    count?: number;
}

export interface SalesPaginatedResult<T> {
    items: T[];
    pagination: SalesPaginationMeta;
}

export interface SalesRequestOptions {
    signal?: AbortSignal;
    headers?: Record<string, string>;
    timeout?: number;
}

interface SalesSuccessEnvelope<T> {
    success: true;
    data: T;
}

interface SalesPaginatedEnvelope<T> {
    success: true;
    data: T[];
    pagination?: SalesPaginationMeta;
}

const isSuccessEnvelope = <T>(value: unknown): value is SalesSuccessEnvelope<T> => {
    if (!value || typeof value !== "object") return false;
    const candidate = value as { success?: unknown };
    return candidate.success === true;
};

const isPaginatedEnvelope = <T>(value: unknown): value is SalesPaginatedEnvelope<T> => {
    if (!isSuccessEnvelope<unknown>(value)) return false;
    const candidate = value as { data?: unknown };
    return Array.isArray(candidate.data);
};

const unwrap = <T>(response: AxiosResponse<unknown>): T => {
    const body = response.data;
    if (isSuccessEnvelope<T>(body)) return body.data;
    if (body && typeof body === "object" && !("success" in (body as Record<string, unknown>))) return body as T;
    throw SalesApiError.fromEnvelope(response.status, body);
};

const unwrapPaginated = <T>(response: AxiosResponse<unknown>): SalesPaginatedResult<T> => {
    const body = response.data;
    if (isPaginatedEnvelope<T>(body)) return { items: body.data, pagination: body.pagination ?? {} };
    if (body && typeof body === "object" && !("success" in (body as Record<string, unknown>))) return { items: body as T[], pagination: {} };
    throw SalesApiError.fromEnvelope(response.status, body);
};

const unwrapVoid = (response: AxiosResponse<unknown>): void => {
    const body = response.data;
    if (body === undefined || body === null || body === "") return;
    if (isSuccessEnvelope<unknown>(body)) return;
    throw SalesApiError.fromEnvelope(response.status, body);
};

const isCancel = (error: unknown): boolean => {
    if (!error || typeof error !== "object") return false;
    const candidate = error as { code?: string; name?: string };
    return candidate.code === "ERR_CANCELED" || candidate.name === "CanceledError" || candidate.name === "AbortError";
};

const wrapError = (error: unknown): SalesApiError => {
    if (isCancel(error)) return new SalesCancelledError();
    return SalesApiError.fromUnknown(error);
};

export class SalesBaseService {
    protected async request<T>(config: AxiosRequestConfig, options: SalesRequestOptions = {}): Promise<T> {
        try {
            const response = await salesApiClient.request<unknown>({
                ...config,
                signal: options.signal ?? config.signal,
                timeout: options.timeout ?? config.timeout,
                headers: { ...(config.headers as Record<string, string> | undefined), ...(options.headers ?? {}) },
            });
            return unwrap<T>(response);
        } catch (error) {
            throw wrapError(error);
        }
    }

    protected async requestPaginated<T>(config: AxiosRequestConfig, options: SalesRequestOptions = {}): Promise<SalesPaginatedResult<T>> {
        try {
            const response = await salesApiClient.request<unknown>({
                ...config,
                signal: options.signal ?? config.signal,
                timeout: options.timeout ?? config.timeout,
                headers: { ...(config.headers as Record<string, string> | undefined), ...(options.headers ?? {}) },
            });
            return unwrapPaginated<T>(response);
        } catch (error) {
            throw wrapError(error);
        }
    }

    protected async requestVoid(config: AxiosRequestConfig, options: SalesRequestOptions = {}): Promise<void> {
        try {
            const response = await salesApiClient.request<unknown>({
                ...config,
                signal: options.signal ?? config.signal,
                timeout: options.timeout ?? config.timeout,
                headers: { ...(config.headers as Record<string, string> | undefined), ...(options.headers ?? {}) },
            });
            unwrapVoid(response);
        } catch (error) {
            throw wrapError(error);
        }
    }
}

export const isSalesPaginatedResult = <T>(value: unknown): value is SalesPaginatedResult<T> => {
    if (!value || typeof value !== "object") return false;
    const candidate = value as { items?: unknown; pagination?: unknown };
    return Array.isArray(candidate.items) && typeof candidate.pagination === "object" && candidate.pagination !== null;
};

export type SalesQueryParams = Record<string, string>;

export const buildSalesQuery = <T extends object>(filters: T): SalesQueryParams => {
    const params: SalesQueryParams = {};
    for (const [key, value] of Object.entries(filters)) {
        if (Array.isArray(value)) {
            if (value.length > 0) {
                params[key] = value.join(",");
            }
        } else if (typeof value === "boolean" || typeof value === "number") {
            params[key] = String(value);
        } else if (typeof value === "string" && value.length > 0) {
            params[key] = value;
        }
    }
    return params;
};