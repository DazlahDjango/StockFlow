export class ApiError extends Error {
    public readonly code: string;
    public readonly status: number;
    public readonly details?: Record<string, unknown>;

    constructor(message: string, code: string, status: number, details?: Record<string, unknown>) {
        super(message);
        this.name = "ApiError";
        this.code = code;
        this.status = status;
        this.details = details;
        Object.setPrototypeOf(this, new.target.prototype);
    }

    static fromResponse(status: number, body: any): ApiError {
        if (body && body.error) {
            return new ApiError(body.error.message || "An error occurred", body.error.code || "unknown_error", status, body.error.details);
        }
        return new ApiError("An unexpected error occurred", "unknown_error", status);
    }

    static fromUnknown(error: unknown): ApiError {
        if (error instanceof ApiError) return error;
        if (error instanceof Error) return new ApiError(error.message, "network_error", 0);
        return new ApiError("An unknown error occurred", "unknown_error", 0);
    }
}

export class CancelledError extends ApiError {
    constructor() {
        super("Request was cancelled", "request_cancelled", 0);
        this.name = "CancelledError";
    }
}

export interface SerializableApiError {
    name: string;
    message: string;
    code: string;
    status: number;
    details?: Record<string, unknown>;
}

export const serializeApiError = (error: unknown): SerializableApiError => {
    const apiError = ApiError.fromUnknown(error);
    return {
        name: apiError.name,
        message: apiError.message,
        code: apiError.code,
        status: apiError.status,
        ...(apiError.details ? { details: apiError.details } : {}),
    };
};