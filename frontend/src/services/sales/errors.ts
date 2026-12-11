// frontend/src/services/sales/errors.ts

import axios from "axios";

export interface ApiErrorPayload {
    code?: string;
    message?: string;
    status?: number;
    details?: unknown;
}

export interface ApiErrorEnvelope {
    error?: ApiErrorPayload;
}

export class SalesApiError extends Error {
    readonly code: string;
    readonly status: number;
    readonly details: unknown;

    constructor(message: string, code: string, status: number, details: unknown = null) {
        super(message);
        this.name = "SalesApiError";
        this.code = code;
        this.status = status;
        this.details = details;
    }

    static fromEnvelope(status: number, body: unknown): SalesApiError {
        const envelope = (body ?? {}) as ApiErrorEnvelope;
        const payload = envelope.error ?? {};
        return new SalesApiError(payload.message ?? "An unexpected error occurred.", payload.code ?? "unknown_error", payload.status ?? status, payload.details ?? null);
    }

    static fromAxiosError(error: unknown): SalesApiError {
        if (axios.isAxiosError(error)) {
            const status = error.response?.status ?? 0;
            if (error.response?.data) return SalesApiError.fromEnvelope(status, error.response.data);
            if (error.code === "ECONNABORTED") return new SalesApiError("The request timed out.", "timeout", status);
            if (error.code === "ERR_NETWORK") return new SalesApiError("Unable to reach the server.", "network_error", status);
            return new SalesApiError(error.message, error.code ?? "request_failed", status);
        }
        if (error instanceof Error) return new SalesApiError(error.message, "unexpected_error", 0);
        return new SalesApiError("An unexpected error occurred.", "unknown_error", 0);
    }

    static fromUnknown(error: unknown): SalesApiError {
        if (error instanceof SalesApiError) return error;
        return SalesApiError.fromAxiosError(error);
    }

    isValidation(): boolean {
        return this.status === 400 || this.code === "validation_error" || this.code === "sales_validation_error";
    }

    isNotFound(): boolean {
        return this.status === 404;
    }

    isUnauthorized(): boolean {
        return this.status === 401;
    }

    isForbidden(): boolean {
        return this.status === 403;
    }

    isConflict(): boolean {
        return this.status === 409;
    }

    isUnprocessable(): boolean {
        return this.status === 422;
    }

    isRateLimited(): boolean {
        return this.status === 429;
    }
}

export class SalesCancelledError extends SalesApiError {
    constructor() {
        super("The request was cancelled.", "cancelled", 0);
        this.name = "SalesCancelledError";
    }
}

export const isSalesApiError = (value: unknown): value is SalesApiError => value instanceof SalesApiError;

export const isSalesCancelledError = (value: unknown): value is SalesCancelledError => value instanceof SalesCancelledError;