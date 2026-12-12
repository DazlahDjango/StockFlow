// frontend/src/services/suppliers/errors.ts

export class ApiError extends Error {
    public readonly status: number;
    public readonly code: string;
    public readonly details: Record<string, unknown> | null;

    constructor(status: number, code: string, message: string, details: Record<string, unknown> | null = null) {
        super(message);
        this.name = "ApiError";
        this.status = status;
        this.code = code;
        this.details = details;
    }

    static fromResponse(status: number, body: unknown): ApiError {
        const payload = body as { error?: { code?: string; message?: string; details?: Record<string, unknown> } };
        const code = payload?.error?.code ?? "unknown_error";
        const message = payload?.error?.message ?? "An unexpected error occurred.";
        const details = payload?.error?.details ?? null;
        return new ApiError(status, code, message, details);
    }

    static fromUnknown(error: unknown): ApiError {
        if (error instanceof ApiError) return error;
        if (error && typeof error === "object" && "response" in error) {
            const axiosError = error as { response?: { status?: number; data?: unknown }; message?: string };
            if (axiosError.response) {
                return ApiError.fromResponse(axiosError.response.status ?? 500, axiosError.response.data);
            }
            return new ApiError(500, "network_error", axiosError.message ?? "Network error");
        }
        return new ApiError(500, "unknown_error", "An unexpected error occurred.");
    }
}

export class CancelledError extends ApiError {
    constructor(message = "Request was cancelled.") {
        super(0, "cancelled", message);
        this.name = "CancelledError";
    }
}

export class NetworkError extends ApiError {
    constructor(message = "Network request failed.") {
        super(0, "network_error", message);
        this.name = "NetworkError";
    }
}

export class AuthError extends ApiError {
    constructor(message = "Authentication required.") {
        super(401, "not_authenticated", message);
        this.name = "AuthError";
    }
}

export class PermissionError extends ApiError {
    constructor(message = "You do not have permission to perform this action.") {
        super(403, "permission_denied", message);
        this.name = "PermissionError";
    }
}

export class NotFoundError extends ApiError {
    constructor(message = "Resource not found.") {
        super(404, "not_found", message);
        this.name = "NotFoundError";
    }
}

export class ConflictError extends ApiError {
    constructor(code = "conflict", message = "Resource conflict.", details: Record<string, unknown> | null = null) {
        super(409, code, message, details);
        this.name = "ConflictError";
    }
}

export class ValidationError extends ApiError {
    constructor(message = "Validation failed.", details: Record<string, unknown> | null = null) {
        super(422, "validation_error", message, details);
        this.name = "ValidationError";
    }
}

export class QuotaExceededError extends ApiError {
    constructor(message = "A quota has been exceeded.", details: Record<string, unknown> | null = null) {
        super(409, "supplier_quota_exceeded", message, details);
        this.name = "QuotaExceededError";
    }
}