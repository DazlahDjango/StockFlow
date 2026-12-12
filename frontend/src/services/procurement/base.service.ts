import type { AxiosRequestConfig, AxiosResponse } from "axios";
import { procurementApiClient } from "@/services/config/clients";
import {
    ProcurementApiError,
    ProcurementConflictError,
    ProcurementIntegrationError,
    ProcurementNotFoundError,
    ProcurementPermissionError,
    ProcurementUnknownError,
    ProcurementValidationError,
    type ProcurementErrorDetail,
} from "./errors";

export interface ProcurementPaginationMeta {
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

export interface ProcurementPaginatedResult<T> {
    items: T[];
    pagination: ProcurementPaginationMeta;
}

export interface ProcurementRequestOptions {
    signal?: AbortSignal;
    headers?: Record<string, string>;
    timeout?: number;
    skipAuthRefresh?: boolean;
}

interface ProcurementSuccessEnvelope<T> {
    data: T;
    meta?: Record<string, unknown>;
}

interface ProcurementPaginatedEnvelope<T> {
    data: T[];
    meta?: ProcurementPaginationMeta;
}

interface ProcurementErrorEnvelope {
    error?: {
        code?: string;
        message?: string;
        status?: number;
        details?: unknown;
    };
}

const isSuccessEnvelope = <T>(value: unknown): value is ProcurementSuccessEnvelope<T> => {
    if (!value || typeof value !== "object") {
        return false;
    }
    return "data" in (value as Record<string, unknown>);
};

const isPaginatedEnvelope = <T>(value: unknown): value is ProcurementPaginatedEnvelope<T> => {
    if (!isSuccessEnvelope<unknown>(value)) {
        return false;
    }
    return Array.isArray((value as ProcurementSuccessEnvelope<unknown>).data);
};

const normalizeDetails = (raw: unknown): ProcurementErrorDetail[] => {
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
        const entries: ProcurementErrorDetail[] = [];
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
    const envelope = raw as ProcurementErrorEnvelope;
    if (envelope.error && typeof envelope.error.message === "string" && envelope.error.message.length > 0) {
        return envelope.error.message;
    }
    return fallback;
};

const extractErrorCode = (raw: unknown, fallback: string): string => {
    if (!raw || typeof raw !== "object") {
        return fallback;
    }
    const envelope = raw as ProcurementErrorEnvelope;
    if (envelope.error && typeof envelope.error.code === "string" && envelope.error.code.length > 0) {
        return envelope.error.code;
    }
    return fallback;
};

const extractErrorDetails = (raw: unknown): ProcurementErrorDetail[] => {
    if (!raw || typeof raw !== "object") {
        return [];
    }
    const envelope = raw as ProcurementErrorEnvelope;
    if (envelope.error && envelope.error.details !== undefined) {
        return normalizeDetails(envelope.error.details);
    }
    return [];
};

const buildApiError = (status: number, raw: unknown): ProcurementApiError => {
    const message = extractErrorMessage(raw, "Procurement request failed.");
    const code = extractErrorCode(raw, "procurement_error");
    const details = extractErrorDetails(raw);
    if (status === 400 || status === 422) {
        return new ProcurementValidationError(message, status, code, details);
    }
    if (status === 401 || status === 403) {
        return new ProcurementPermissionError(message, status, code, details);
    }
    if (status === 404) {
        return new ProcurementNotFoundError(message, status, code, details);
    }
    if (status === 409) {
        return new ProcurementConflictError(message, status, code, details);
    }
    if (status === 502 || status === 503 || status === 504) {
        return new ProcurementIntegrationError(message, status, code, details);
    }
    return new ProcurementUnknownError(message, status, code, details);
};

const isCancel = (error: unknown): boolean => {
    if (!error || typeof error !== "object") {
        return false;
    }
    const candidate = error as { code?: string; name?: string };
    return candidate.code === "ERR_CANCELED" || candidate.name === "CanceledError" || candidate.name === "AbortError";
};

export class ProcurementCancelledError extends Error {
    constructor() {
        super("Procurement request was cancelled.");
        this.name = "ProcurementCancelledError";
    }
}

const toProcurementError = (error: unknown): ProcurementApiError | ProcurementCancelledError => {
    if (isCancel(error)) {
        return new ProcurementCancelledError();
    }
    if (error instanceof ProcurementApiError) {
        return error;
    }
    if (error && typeof error === "object" && "response" in error) {
        const response = (error as { response?: AxiosResponse<unknown> }).response;
        if (response) {
            return buildApiError(response.status, response.data);
        }
    }
    if (error && typeof error === "object" && "request" in error) {
        const message = error instanceof Error ? error.message : "Procurement network request failed.";
        return new ProcurementUnknownError(message, 0, "procurement_network_error");
    }
    const message = error instanceof Error ? error.message : "Procurement request failed.";
    return new ProcurementUnknownError(message, 0, "procurement_unknown_error");
};

const unwrap = <T>(response: AxiosResponse<unknown>): T => {
    const body = response.data;
    if (!isSuccessEnvelope<T>(body)) {
        throw buildApiError(response.status, body);
    }
    return body.data;
};

const unwrapPaginated = <T>(response: AxiosResponse<unknown>): ProcurementPaginatedResult<T> => {
    const body = response.data;
    if (!isPaginatedEnvelope<T>(body)) {
        throw buildApiError(response.status, body);
    }
    return {
        items: body.data,
        pagination: body.meta ?? {},
    };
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

export class ProcurementBaseService {
    protected async request<T>(config: AxiosRequestConfig, options: ProcurementRequestOptions = {}): Promise<T> {
        try {
            const response = await procurementApiClient.request<unknown>({
                ...config,
                signal: options.signal ?? config.signal,
                timeout: options.timeout ?? config.timeout,
                headers: { ...(config.headers as Record<string, string> | undefined), ...(options.headers ?? {}) },
                ...(options.skipAuthRefresh ? { skipAuthRefresh: true } : {}),
            } as AxiosRequestConfig & { skipAuthRefresh?: boolean });
            return unwrap<T>(response);
        } catch (error) {
            throw toProcurementError(error);
        }
    }

    protected async requestPaginated<T>(config: AxiosRequestConfig, options: ProcurementRequestOptions = {}): Promise<ProcurementPaginatedResult<T>> {
        try {
            const response = await procurementApiClient.request<unknown>({
                ...config,
                signal: options.signal ?? config.signal,
                timeout: options.timeout ?? config.timeout,
                headers: { ...(config.headers as Record<string, string> | undefined), ...(options.headers ?? {}) },
                ...(options.skipAuthRefresh ? { skipAuthRefresh: true } : {}),
            } as AxiosRequestConfig & { skipAuthRefresh?: boolean });
            return unwrapPaginated<T>(response);
        } catch (error) {
            throw toProcurementError(error);
        }
    }

    protected async requestVoid(config: AxiosRequestConfig, options: ProcurementRequestOptions = {}): Promise<void> {
        try {
            const response = await procurementApiClient.request<unknown>({
                ...config,
                signal: options.signal ?? config.signal,
                timeout: options.timeout ?? config.timeout,
                headers: { ...(config.headers as Record<string, string> | undefined), ...(options.headers ?? {}) },
                ...(options.skipAuthRefresh ? { skipAuthRefresh: true } : {}),
            } as AxiosRequestConfig & { skipAuthRefresh?: boolean });
            unwrapVoid(response);
        } catch (error) {
            throw toProcurementError(error);
        }
    }
}

export const isProcurementPaginatedResult = <T>(value: unknown): value is ProcurementPaginatedResult<T> => {
    if (!value || typeof value !== "object") {
        return false;
    }
    const candidate = value as { items?: unknown; pagination?: unknown };
    return Array.isArray(candidate.items) && typeof candidate.pagination === "object" && candidate.pagination !== null;
};