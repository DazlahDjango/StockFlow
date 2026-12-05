export class ApiError extends Error {
    readonly code: string;
    readonly status: number;
    readonly details: Record<string, unknown>;

    constructor(message: string, code: string, status: number, details: Record<string, unknown> = {}) {
        super(message);
        this.name = "ApiError";
        this.code = code;
        this.status = status;
        this.details = details;
        Object.setPrototypeOf(this, new.target.prototype);
    }

    static fromResponse(status: number, body: unknown): ApiError {
        const error = body && typeof body === "object" ? (body as { error?: unknown }).error : undefined;
        if (error && typeof error === "object") {
            const payload = error as { code?: unknown; message?: unknown; details?: unknown };
            const details =
                payload.details && typeof payload.details === "object" && !Array.isArray(payload.details)
                    ? (payload.details as Record<string, unknown>)
                    : {};
            return new ApiError(
                typeof payload.message === "string" ? payload.message : "An unexpected error occurred",
                typeof payload.code === "string" ? payload.code : "unknown_error",
                status,
                details,
            );
        }

        return new ApiError("An unexpected error occurred", "unknown_error", status);
    }

    static fromUnknown(error: unknown): ApiError {
        if (error instanceof ApiError) {
            return error;
        }
        if (error && typeof error === "object") {
            const candidate = error as {
                message?: unknown;
                response?: { status?: unknown; data?: unknown };
            };
            if (typeof candidate.response?.status === "number") {
                return ApiError.fromResponse(candidate.response.status, candidate.response.data);
            }
            if (typeof candidate.message === "string") {
                return new ApiError(candidate.message, "network_error", 0);
            }
        }
        return new ApiError("An unknown error occurred", "unknown_error", 0);
    }
}

export class CancelledError extends ApiError {
    constructor() {
        super("Request was cancelled", "request_cancelled", 0);
        this.name = "CancelledError";
    }
}
