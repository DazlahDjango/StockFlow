export interface ApiErrorPayload {
    code: string;
    message: string;
    details?: Record<string, unknown>;
}

export interface ApiErrorResponse {
    success: false;
    error: ApiErrorPayload;
}

export class ApiError extends Error {
    readonly status: number;
    readonly code: string;
    readonly details: Record<string, unknown>;

    constructor(message: string, status: number, code: string, details: Record<string, unknown> = {}) {
        super(message);
        this.name = "ApiError";
        this.status = status;
        this.code = code;
        this.details = details;
    }

    static fromResponse(status: number, body: unknown): ApiError {
        const payload = ApiError.extractPayload(body);
        if (payload === null) {
            return new ApiError(defaultMessageForStatus(status), status, defaultCodeForStatus(status), {});
        }
        return buildApiError(status, payload);
    }

    static fromUnknown(error: unknown): ApiError {
        if (error instanceof ApiError) {
            return error;
        }
        if (error instanceof Error) {
            const maybeResponse = (error as { response?: { status?: number; data?: unknown } }).response;
            if (maybeResponse?.status) {
                return ApiError.fromResponse(maybeResponse.status, maybeResponse.data);
            }
            return new ApiError(error.message || "Network error.", 0, "network_error", {});
        }
        return new ApiError("Unknown error.", 0, "unknown_error", {});
    }

    private static extractPayload(body: unknown): ApiErrorPayload | null {
        if (!body || typeof body !== "object") {
            return null;
        }
        const candidate = body as Partial<ApiErrorResponse> & { error?: unknown };
        if (!candidate.error || typeof candidate.error !== "object") {
            return null;
        }
        const err = candidate.error as Partial<ApiErrorPayload>;
        if (typeof err.message !== "string" || typeof err.code !== "string") {
            return null;
        }
        return {
            code: err.code,
            message: err.message,
            details: (err.details as Record<string, unknown>) ?? {},
        };
    }
}

export class ValidationError extends ApiError {
    constructor(message: string, code: string, details: Record<string, unknown> = {}) {
        super(message, 400, code || "validation_error", details);
        this.name = "ValidationError";
    }

    get fieldErrors(): Record<string, string[]> {
        const result: Record<string, string[]> = {};
        for (const [key, value] of Object.entries(this.details)) {
            if (Array.isArray(value)) {
                result[key] = value.map((v) => String(v));
            } else if (typeof value === "string") {
                result[key] = [value];
            }
        }
        return result;
    }
}

export class AuthenticationError extends ApiError {
    constructor(message: string, code: string, details: Record<string, unknown> = {}) {
        super(message, 401, code || "authentication_error", details);
        this.name = "AuthenticationError";
    }
}

export class PermissionError extends ApiError {
    constructor(message: string, code: string, details: Record<string, unknown> = {}) {
        super(message, 403, code || "permission_denied", details);
        this.name = "PermissionError";
    }
}

export class NotFoundError extends ApiError {
    constructor(message: string, code: string, details: Record<string, unknown> = {}) {
        super(message, 404, code || "not_found", details);
        this.name = "NotFoundError";
    }
}

export class ConflictError extends ApiError {
    constructor(message: string, code: string, details: Record<string, unknown> = {}) {
        super(message, 409, code || "conflict", details);
        this.name = "ConflictError";
    }
}

export class RateLimitError extends ApiError {
    readonly retryAfter: number | null;

    constructor(message: string, code: string, details: Record<string, unknown> = {}, retryAfter: number | null = null) {
        super(message, 429, code || "throttled", details);
        this.name = "RateLimitError";
        this.retryAfter = retryAfter;
    }
}

export class ServerError extends ApiError {
    constructor(message: string, code: string, details: Record<string, unknown> = {}) {
        super(message, 500, code || "internal_error", details);
        this.name = "ServerError";
    }
}

export class NetworkError extends ApiError {
    constructor(message: string, code: string = "network_error") {
        super(message, 0, code, {});
        this.name = "NetworkError";
    }
}

export class CancelledError extends ApiError {
    constructor(message: string = "Request cancelled.") {
        super(message, 0, "request_cancelled", {});
        this.name = "CancelledError";
    }
}

const defaultMessageForStatus = (status: number): string => {
    switch (status) {
        case 400: return "Validation failed.";
        case 401: return "Authentication required.";
        case 403: return "Permission denied.";
        case 404: return "Resource not found.";
        case 409: return "Resource conflict.";
        case 422: return "Unprocessable entity.";
        case 429: return "Too many requests.";
        case 500: return "Server error.";
        case 502: return "Bad gateway.";
        case 503: return "Service unavailable.";
        case 504: return "Gateway timeout.";
        default: return "Request failed.";
    }
};

const defaultCodeForStatus = (status: number): string => {
    switch (status) {
        case 400: return "validation_error";
        case 401: return "authentication_error";
        case 403: return "permission_denied";
        case 404: return "not_found";
        case 409: return "conflict";
        case 422: return "unprocessable_entity";
        case 429: return "throttled";
        case 500: return "internal_error";
        default: return "request_failed";
    }
};

const buildApiError = (status: number, payload: ApiErrorPayload): ApiError => {
    const { code, message, details } = payload;
    const safeDetails = details ?? {}; // <--- FIXED: details may be undefined

    if (status === 400 || status === 422) {
        return new ValidationError(message, code, safeDetails);
    }
    if (status === 401) {
        return new AuthenticationError(message, code, safeDetails);
    }
    if (status === 403) {
        return new PermissionError(message, code, safeDetails);
    }
    if (status === 404) {
        return new NotFoundError(message, code, safeDetails);
    }
    if (status === 409) {
        return new ConflictError(message, code, safeDetails);
    }
    if (status === 429) {
        // <--- FIXED: Bracket notation for dynamic index access + optional chaining
        const rawRetry = safeDetails["retry_after"];
        const retryAfter = typeof rawRetry === "number" ? rawRetry : typeof rawRetry === "string" ? Number.parseFloat(rawRetry) : null;
        return new RateLimitError(message, code, safeDetails, Number.isFinite(retryAfter as number) ? (retryAfter as number) : null);
    }
    if (status >= 500) {
        return new ServerError(message, code, safeDetails);
    }
    return new ApiError(message, status, code, safeDetails);
};

export const isApiError = (error: unknown): error is ApiError => error instanceof ApiError;
export const isValidationError = (error: unknown): error is ValidationError => error instanceof ValidationError;
export const isAuthenticationError = (error: unknown): error is AuthenticationError => error instanceof AuthenticationError;
export const isPermissionError = (error: unknown): error is PermissionError => error instanceof PermissionError;
export const isNotFoundError = (error: unknown): error is NotFoundError => error instanceof NotFoundError;
export const isConflictError = (error: unknown): error is ConflictError => error instanceof ConflictError;
export const isRateLimitError = (error: unknown): error is RateLimitError => error instanceof RateLimitError;
export const isServerError = (error: unknown): error is ServerError => error instanceof ServerError;
export const isNetworkError = (error: unknown): error is NetworkError => error instanceof NetworkError;