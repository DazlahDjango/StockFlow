// frontend/src/services/reporting/base.service.ts

import type { AxiosRequestConfig, AxiosResponse } from "axios";
import { reportingApiClient } from "@/services/config/clients";
import {
    ReportingApiError,
    ReportingConflictError,
    ReportingGoneError,
    ReportingIntegrationError,
    ReportingNotFoundError,
    ReportingPermissionError,
    ReportingUnknownError,
    ReportingValidationError,
    type ReportingErrorDetail,
} from "./errors";

export interface ReportingPaginationMeta {
    page?: number;
    page_size?: number;
    pages?: number;
    count?: number;
    has_next?: boolean;
    has_previous?: boolean;
}

export interface ReportingPaginatedResult<T> {
    items: T[];
    pagination: ReportingPaginationMeta;
}

export interface ReportingRequestOptions {
    signal?: AbortSignal;
    headers?: Record<string, string>;
    timeout?: number;
    skipAuthRefresh?: boolean;
}

interface ReportingSuccessEnvelope<T> {
    data: T;
    meta?: Record<string, unknown>;
}

interface ReportingErrorEnvelope {
    error?: {
        code?: string;
        message?: string;
        status?: number;
        details?: unknown;
    };
}

const isSuccessEnvelope = <T>(value: unknown): value is ReportingSuccessEnvelope<T> => {
    if (!value || typeof value !== "object") return false;
    return "data" in (value as Record<string, unknown>);
};

const normalizeDetails = (raw: unknown): ReportingErrorDetail[] => {
    if (raw === null || raw === undefined) return [];
    if (Array.isArray(raw)) {
        return raw.map((item) => {
            if (typeof item === "string") return { message: item };
            if (item && typeof item === "object") {
                const candidate = item as { field?: string; message?: string; code?: string };
                return { field: candidate.field, message: candidate.message ?? "", code: candidate.code };
            }
            return { message: String(item) };
        });
    }
    if (typeof raw === "object") {
        const entries: ReportingErrorDetail[] = [];
        for (const [field, value] of Object.entries(raw as Record<string, unknown>)) {
            if (Array.isArray(value)) {
                for (const entry of value) entries.push({ field, message: String(entry) });
            } else {
                entries.push({ field, message: String(value) });
            }
        }
        return entries;
    }
    return [{ message: String(raw) }];
};

const extractErrorMessage = (raw: unknown, fallback: string): string => {
    if (!raw || typeof raw !== "object") return fallback;
    const envelope = raw as ReportingErrorEnvelope;
    if (envelope.error && typeof envelope.error.message === "string" && envelope.error.message.length > 0) return envelope.error.message;
    return fallback;
};

const extractErrorCode = (raw: unknown, fallback: string): string => {
    if (!raw || typeof raw !== "object") return fallback;
    const envelope = raw as ReportingErrorEnvelope;
    if (envelope.error && typeof envelope.error.code === "string" && envelope.error.code.length > 0) return envelope.error.code;
    return fallback;
};

const extractErrorDetails = (raw: unknown): ReportingErrorDetail[] => {
    if (!raw || typeof raw !== "object") return [];
    const envelope = raw as ReportingErrorEnvelope;
    if (envelope.error && envelope.error.details !== undefined) return normalizeDetails(envelope.error.details);
    return [];
};

const buildApiError = (status: number, raw: unknown): ReportingApiError => {
    const message = extractErrorMessage(raw, "Reporting request failed.");
    const code = extractErrorCode(raw, "reporting_error");
    const details = extractErrorDetails(raw);
    if (status === 400 || status === 422) return new ReportingValidationError(message, status, code, details);
    if (status === 401 || status === 403) return new ReportingPermissionError(message, status, code, details);
    if (status === 404) return new ReportingNotFoundError(message, status, code, details);
    if (status === 409) return new ReportingConflictError(message, status, code, details);
    if (status === 410) return new ReportingGoneError(message, status, code, details);
    if (status === 502 || status === 503 || status === 504) return new ReportingIntegrationError(message, status, code, details);
    return new ReportingUnknownError(message, status, code, details);
};

const isCancel = (error: unknown): boolean => {
    if (!error || typeof error !== "object") return false;
    const candidate = error as { code?: string; name?: string };
    return candidate.code === "ERR_CANCELED" || candidate.name === "CanceledError" || candidate.name === "AbortError";
};

export class ReportingCancelledError extends Error {
    constructor() {
        super("Reporting request was cancelled.");
        this.name = "ReportingCancelledError";
    }
}

const toReportingError = (error: unknown): ReportingApiError | ReportingCancelledError => {
    if (isCancel(error)) return new ReportingCancelledError();
    if (error instanceof ReportingApiError) return error;
    if (error && typeof error === "object" && "response" in error) {
        const response = (error as { response?: AxiosResponse<unknown> }).response;
        if (response) return buildApiError(response.status, response.data);
    }
    if (error && typeof error === "object" && "request" in error) {
        const message = error instanceof Error ? error.message : "Reporting network request failed.";
        return new ReportingUnknownError(message, 0, "reporting_network_error");
    }
    const message = error instanceof Error ? error.message : "Reporting request failed.";
    return new ReportingUnknownError(message, 0, "reporting_unknown_error");
};

const unwrap = <T>(response: AxiosResponse<unknown>): T => {
    const body = response.data;
    if (response.status === 204) return undefined as T;
    if (body === null || body === undefined || body === "") return undefined as T;
    if (!isSuccessEnvelope<T>(body)) throw buildApiError(response.status, body);
    return body.data;
};

const unwrapPaginated = <T>(response: AxiosResponse<unknown>): ReportingPaginatedResult<T> => {
    const body = response.data;
    if (isSuccessEnvelope<T[]>(body)) {
        return { items: body.data, pagination: (body.meta as ReportingPaginationMeta | undefined) ?? {} };
    }
    if (Array.isArray(body)) {
        return { items: body as T[], pagination: {} };
    }
    throw buildApiError(response.status, body);
};

const unwrapVoid = (response: AxiosResponse<unknown>): void => {
    const body = response.data;
    if (response.status === 204) return;
    if (body === null || body === undefined || body === "") return;
    if (!isSuccessEnvelope<unknown>(body)) throw buildApiError(response.status, body);
};

const unwrapBlob = (response: AxiosResponse<unknown>): Blob => {
    const body = response.data;
    if (body instanceof Blob) return body;
    if (typeof body === "string") return new Blob([body], { type: (response.headers as Record<string, string>)["content-type"] ?? "application/octet-stream" });
    return new Blob([JSON.stringify(body ?? {})], { type: "application/json" });
};

export class ReportingBaseService {
    protected async request<T>(config: AxiosRequestConfig, options: ReportingRequestOptions = {}): Promise<T> {
        try {
            const response = await reportingApiClient.request<unknown>({
                ...config,
                signal: options.signal ?? config.signal,
                timeout: options.timeout ?? config.timeout,
                headers: { ...(config.headers as Record<string, string> | undefined), ...(options.headers ?? {}) },
                ...(options.skipAuthRefresh ? { skipAuthRefresh: true } : {}),
            } as AxiosRequestConfig & { skipAuthRefresh?: boolean });
            return unwrap<T>(response);
        } catch (error) {
            throw toReportingError(error);
        }
    }

    protected async requestPaginated<T>(config: AxiosRequestConfig, options: ReportingRequestOptions = {}): Promise<ReportingPaginatedResult<T>> {
        try {
            const response = await reportingApiClient.request<unknown>({
                ...config,
                signal: options.signal ?? config.signal,
                timeout: options.timeout ?? config.timeout,
                headers: { ...(config.headers as Record<string, string> | undefined), ...(options.headers ?? {}) },
                ...(options.skipAuthRefresh ? { skipAuthRefresh: true } : {}),
            } as AxiosRequestConfig & { skipAuthRefresh?: boolean });
            return unwrapPaginated<T>(response);
        } catch (error) {
            throw toReportingError(error);
        }
    }

    protected async requestVoid(config: AxiosRequestConfig, options: ReportingRequestOptions = {}): Promise<void> {
        try {
            const response = await reportingApiClient.request<unknown>({
                ...config,
                signal: options.signal ?? config.signal,
                timeout: options.timeout ?? config.timeout,
                headers: { ...(config.headers as Record<string, string> | undefined), ...(options.headers ?? {}) },
                ...(options.skipAuthRefresh ? { skipAuthRefresh: true } : {}),
            } as AxiosRequestConfig & { skipAuthRefresh?: boolean });
            unwrapVoid(response);
        } catch (error) {
            throw toReportingError(error);
        }
    }

    protected async requestBlob(config: AxiosRequestConfig, options: ReportingRequestOptions = {}): Promise<{ blob: Blob; headers: Record<string, string> }> {
        try {
            const response = await reportingApiClient.request<unknown>({
                ...config,
                responseType: "blob",
                signal: options.signal ?? config.signal,
                timeout: options.timeout ?? config.timeout,
                headers: { ...(config.headers as Record<string, string> | undefined), ...(options.headers ?? {}) },
                ...(options.skipAuthRefresh ? { skipAuthRefresh: true } : {}),
            } as AxiosRequestConfig & { skipAuthRefresh?: boolean });
            return { blob: unwrapBlob(response), headers: (response.headers as Record<string, string>) ?? {} };
        } catch (error) {
            throw toReportingError(error);
        }
    }
}

export const isReportingPaginatedResult = <T>(value: unknown): value is ReportingPaginatedResult<T> => {
    if (!value || typeof value !== "object") return false;
    const candidate = value as { items?: unknown; pagination?: unknown };
    return Array.isArray(candidate.items) && typeof candidate.pagination === "object" && candidate.pagination !== null;
};