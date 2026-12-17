import type { AxiosRequestConfig, AxiosResponse } from "axios";
import { inventoryApiClient } from "@/services/config/clients";
import {
    InventoryApiError,
    InventoryConflictError,
    InventoryIntegrationError,
    InventoryNotFoundError,
    InventoryPermissionError,
    InventoryUnknownError,
    InventoryValidationError,
    type InventoryErrorDetail,
} from "./errors";

export interface InventoryPaginationMeta {
    page?: number;
    page_size?: number;
    total_pages?: number;
    total_count?: number;
    next?: string | null;
    previous?: string | null;
    count?: number;
    limit?: number;
    offset?: number;
}

export interface InventoryPaginatedResult<T> {
    items: T[];
    pagination: InventoryPaginationMeta;
}

export interface InventoryRequestOptions {
    signal?: AbortSignal;
    headers?: Record<string, string>;
    timeout?: number;
    skipAuthRefresh?: boolean;
}

interface InventorySuccessEnvelope<T> {
    data: T;
    meta?: Record<string, unknown>;
}

interface InventoryErrorEnvelope {
    error?: {
        code?: string;
        message?: string;
        status?: number;
        details?: unknown;
    };
}

const isSuccessEnvelope = <T>(value: unknown): value is InventorySuccessEnvelope<T> => {
    if (!value || typeof value !== "object") {
        return false;
    }
    return "data" in (value as Record<string, unknown>);
};

const normalizeDetails = (raw: unknown): InventoryErrorDetail[] => {
    if (raw === null || raw === undefined) {
        return [];
    }
    if (Array.isArray(raw)) {
        return raw.map((item) => {
            if (typeof item === "string") {
                return { message: item };
            }
            if (item && typeof item === "object") {
                const candidate = item as { field?: string; message?: string; code?: string };
                return { field: candidate.field, message: candidate.message ?? "", code: candidate.code };
            }
            return { message: String(item) };
        });
    }
    if (typeof raw === "object") {
        const entries: InventoryErrorDetail[] = [];
        for (const [field, value] of Object.entries(raw as Record<string, unknown>)) {
            if (Array.isArray(value)) {
                for (const entry of value) {
                    entries.push({ field, message: String(entry) });
                }
            } else {
                entries.push({ field, message: String(value) });
            }
        }
        return entries;
    }
    return [{ message: String(raw) }];
};

const extractErrorMessage = (raw: unknown, fallback: string): string => {
    if (!raw || typeof raw !== "object") {
        return fallback;
    }
    const envelope = raw as InventoryErrorEnvelope;
    if (envelope.error && typeof envelope.error.message === "string" && envelope.error.message.length > 0) {
        return envelope.error.message;
    }
    return fallback;
};

const extractErrorCode = (raw: unknown, fallback: string): string => {
    if (!raw || typeof raw !== "object") {
        return fallback;
    }
    const envelope = raw as InventoryErrorEnvelope;
    if (envelope.error && typeof envelope.error.code === "string" && envelope.error.code.length > 0) {
        return envelope.error.code;
    }
    return fallback;
};

const extractErrorDetails = (raw: unknown): InventoryErrorDetail[] => {
    if (!raw || typeof raw !== "object") {
        return [];
    }
    const envelope = raw as InventoryErrorEnvelope;
    if (envelope.error && envelope.error.details !== undefined) {
        return normalizeDetails(envelope.error.details);
    }
    return [];
};

const buildApiError = (status: number, raw: unknown): InventoryApiError => {
    const message = extractErrorMessage(raw, "Inventory request failed.");
    const code = extractErrorCode(raw, "inventory_error");
    const details = extractErrorDetails(raw);
    if (status === 400 || status === 422) {
        return new InventoryValidationError(message, status, code, details);
    }
    if (status === 401 || status === 403) {
        return new InventoryPermissionError(message, status, code, details);
    }
    if (status === 404) {
        return new InventoryNotFoundError(message, status, code, details);
    }
    if (status === 409) {
        return new InventoryConflictError(message, status, code, details);
    }
    if (status === 502 || status === 503 || status === 504) {
        return new InventoryIntegrationError(message, status, code, details);
    }
    return new InventoryUnknownError(message, status, code, details);
};

const isCancel = (error: unknown): boolean => {
    if (!error || typeof error !== "object") {
        return false;
    }
    const candidate = error as { code?: string; name?: string };
    return candidate.code === "ERR_CANCELED" || candidate.name === "CanceledError" || candidate.name === "AbortError";
};

export class InventoryCancelledError extends Error {
    constructor() {
        super("Inventory request was cancelled.");
        this.name = "InventoryCancelledError";
    }
}

const toInventoryError = (error: unknown): InventoryApiError | InventoryCancelledError => {
    if (isCancel(error)) {
        return new InventoryCancelledError();
    }
    if (error instanceof InventoryApiError) {
        return error;
    }
    if (error && typeof error === "object" && "response" in error) {
        const response = (error as { response?: AxiosResponse<unknown> }).response;
        if (response) {
            return buildApiError(response.status, response.data);
        }
    }
    if (error && typeof error === "object" && "request" in error) {
        const message = error instanceof Error ? error.message : "Inventory network request failed.";
        return new InventoryUnknownError(message, 0, "inventory_network_error");
    }
    const message = error instanceof Error ? error.message : "Inventory request failed.";
    return new InventoryUnknownError(message, 0, "inventory_unknown_error");
};

const unwrap = <T>(response: AxiosResponse<unknown>): T => {
    const body = response.data;
    if (!isSuccessEnvelope<T>(body)) {
        throw buildApiError(response.status, body);
    }
    return body.data;
};

const normalizePaginated = <T>(data: unknown, meta: unknown): InventoryPaginatedResult<T> | null => {
    if (Array.isArray(data)) {
        return {
            items: data as T[],
            pagination: meta && typeof meta === "object" ? meta as InventoryPaginationMeta : {},
        };
    }

    if (!data || typeof data !== "object" || !Array.isArray((data as Record<string, unknown>)["results"])) {
        return null;
    }

    const page = data as Record<string, unknown>;
    const pagination: InventoryPaginationMeta = {};
    if (typeof page["count"] === "number") {
        pagination.count = page["count"];
        pagination.total_count = page["count"];
    }
    if (typeof page["next"] === "string" || page["next"] === null) pagination.next = page["next"];
    if (typeof page["previous"] === "string" || page["previous"] === null) pagination.previous = page["previous"];

    return { items: page["results"] as T[], pagination };
};

const unwrapPaginated = <T>(response: AxiosResponse<unknown>): InventoryPaginatedResult<T> => {
    const body = response.data;
    if (!isSuccessEnvelope<unknown>(body)) {
        throw buildApiError(response.status, body);
    }
    const result = normalizePaginated<T>(body.data, body.meta);
    if (!result) throw buildApiError(response.status, body);
    return result;
};

const unwrapVoid = (response: AxiosResponse<unknown>): void => {
    const body = response.data;
    if (body === null || body === undefined || body === "") {
        return;
    }
    if (!isSuccessEnvelope<unknown>(body)) {
        throw buildApiError(response.status, body);
    }
};

export class InventoryBaseService {
    protected async request<T>(config: AxiosRequestConfig, options: InventoryRequestOptions = {}): Promise<T> {
        try {
            const response = await inventoryApiClient.request<unknown>({
                ...config,
                signal: options.signal ?? config.signal,
                timeout: options.timeout ?? config.timeout,
                headers: { ...(config.headers as Record<string, string> | undefined), ...(options.headers ?? {}) },
                ...(options.skipAuthRefresh ? { skipAuthRefresh: true } : {}),
            } as AxiosRequestConfig & { skipAuthRefresh?: boolean });
            return unwrap<T>(response);
        } catch (error) {
            throw toInventoryError(error);
        }
    }

    protected async requestPaginated<T>(config: AxiosRequestConfig, options: InventoryRequestOptions = {}): Promise<InventoryPaginatedResult<T>> {
        try {
            const response = await inventoryApiClient.request<unknown>({
                ...config,
                signal: options.signal ?? config.signal,
                timeout: options.timeout ?? config.timeout,
                headers: { ...(config.headers as Record<string, string> | undefined), ...(options.headers ?? {}) },
                ...(options.skipAuthRefresh ? { skipAuthRefresh: true } : {}),
            } as AxiosRequestConfig & { skipAuthRefresh?: boolean });
            return unwrapPaginated<T>(response);
        } catch (error) {
            throw toInventoryError(error);
        }
    }

    protected async requestVoid(config: AxiosRequestConfig, options: InventoryRequestOptions = {}): Promise<void> {
        try {
            const response = await inventoryApiClient.request<unknown>({
                ...config,
                signal: options.signal ?? config.signal,
                timeout: options.timeout ?? config.timeout,
                headers: { ...(config.headers as Record<string, string> | undefined), ...(options.headers ?? {}) },
                ...(options.skipAuthRefresh ? { skipAuthRefresh: true } : {}),
            } as AxiosRequestConfig & { skipAuthRefresh?: boolean });
            unwrapVoid(response);
        } catch (error) {
            throw toInventoryError(error);
        }
    }
}

export const isInventoryPaginatedResult = <T>(value: unknown): value is InventoryPaginatedResult<T> => {
    if (!value || typeof value !== "object") {
        return false;
    }
    const candidate = value as { items?: unknown; pagination?: unknown };
    return Array.isArray(candidate.items) && typeof candidate.pagination === "object" && candidate.pagination !== null;
};