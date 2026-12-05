// frontend/src/services/catalog/errors.ts

export interface ApiErrorPayload {
    code: string;
    message: string;
    details?: Record<string, unknown>;
}

export interface ApiErrorResponse {
    success: false;
    error: ApiErrorPayload;
}

export class CatalogApiError extends Error {
    readonly status: number;
    readonly code: string;
    readonly details: Record<string, unknown>;

    constructor(message: string, status: number, code: string, details: Record<string, unknown> = {}) {
        super(message);
        this.name = "CatalogApiError";
        this.status = status;
        this.code = code;
        this.details = details;
    }

    static fromResponse(status: number, body: unknown): CatalogApiError {
        const payload = CatalogApiError.extractPayload(body);
        if (payload === null) {
            return new CatalogApiError(defaultMessageForStatus(status), status, defaultCodeForStatus(status), {});
        }
        return buildCatalogApiError(status, payload);
    }

    static fromUnknown(error: unknown): CatalogApiError {
        if (error instanceof CatalogApiError) return error;
        if (error instanceof Error) {
            const maybeResponse = (error as { response?: { status?: number; data?: unknown } }).response;
            if (maybeResponse?.status) {
                return CatalogApiError.fromResponse(maybeResponse.status, maybeResponse.data);
            }
            return new CatalogApiError(error.message || "Network error.", 0, "network_error", {});
        }
        return new CatalogApiError("Unknown error.", 0, "unknown_error", {});
    }

    private static extractPayload(body: unknown): ApiErrorPayload | null {
        if (!body || typeof body !== "object") return null;
        const candidate = body as Partial<ApiErrorResponse> & { error?: unknown };
        if (!candidate.error || typeof candidate.error !== "object") return null;
        const err = candidate.error as Partial<ApiErrorPayload>;
        if (typeof err.message !== "string" || typeof err.code !== "string") return null;
        return {
            code: err.code,
            message: err.message,
            details: (err.details as Record<string, unknown>) ?? {},
        };
    }
}

export class CatalogValidationError extends CatalogApiError {
    constructor(message: string, code: string, details: Record<string, unknown> = {}) {
        super(message, 400, code || "validation_error", details);
        this.name = "CatalogValidationError";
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

export class CatalogAuthenticationError extends CatalogApiError {
    constructor(message: string, code: string, details: Record<string, unknown> = {}) {
        super(message, 401, code || "authentication_error", details);
        this.name = "CatalogAuthenticationError";
    }
}

export class CatalogPermissionError extends CatalogApiError {
    constructor(message: string, code: string, details: Record<string, unknown> = {}) {
        super(message, 403, code || "permission_denied", details);
        this.name = "CatalogPermissionError";
    }
}

export class CatalogNotFoundError extends CatalogApiError {
    constructor(message: string, code: string, details: Record<string, unknown> = {}) {
        super(message, 404, code || "not_found", details);
        this.name = "CatalogNotFoundError";
    }
}

export class CatalogConflictError extends CatalogApiError {
    constructor(message: string, code: string, details: Record<string, unknown> = {}) {
        super(message, 409, code || "conflict", details);
        this.name = "CatalogConflictError";
    }
}

export class CatalogUnprocessableError extends CatalogApiError {
    constructor(message: string, code: string, details: Record<string, unknown> = {}) {
        super(message, 422, code || "unprocessable_entity", details);
        this.name = "CatalogUnprocessableError";
    }
}

export class CatalogRateLimitError extends CatalogApiError {
    readonly retryAfter: number | null;

    constructor(message: string, code: string, details: Record<string, unknown> = {}, retryAfter: number | null = null) {
        super(message, 429, code || "throttled", details);
        this.name = "CatalogRateLimitError";
        this.retryAfter = retryAfter;
    }
}

export class CatalogServerError extends CatalogApiError {
    constructor(message: string, code: string, details: Record<string, unknown> = {}) {
        super(message, 500, code || "internal_error", details);
        this.name = "CatalogServerError";
    }
}

export class CatalogNetworkError extends CatalogApiError {
    constructor(message: string, code: string = "network_error") {
        super(message, 0, code, {});
        this.name = "CatalogNetworkError";
    }
}

export class CatalogCancelledError extends CatalogApiError {
    constructor(message: string = "Request cancelled.") {
        super(message, 0, "request_cancelled", {});
        this.name = "CatalogCancelledError";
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

const buildCatalogApiError = (status: number, payload: ApiErrorPayload): CatalogApiError => {
    const { code, message, details } = payload;
    const safeDetails = details ?? {};
    if (status === 400) return new CatalogValidationError(message, code, safeDetails);
    if (status === 401) return new CatalogAuthenticationError(message, code, safeDetails);
    if (status === 403) return new CatalogPermissionError(message, code, safeDetails);
    if (status === 404) return new CatalogNotFoundError(message, code, safeDetails);
    if (status === 409) return new CatalogConflictError(message, code, safeDetails);
    if (status === 422) return new CatalogUnprocessableError(message, code, safeDetails);
    if (status === 429) {
        const rawRetry = safeDetails["retry_after"];
        const retryAfter = typeof rawRetry === "number" ? rawRetry : typeof rawRetry === "string" ? Number.parseFloat(rawRetry) : null;
        return new CatalogRateLimitError(message, code, safeDetails, Number.isFinite(retryAfter as number) ? (retryAfter as number) : null);
    }
    if (status >= 500) return new CatalogServerError(message, code, safeDetails);
    return new CatalogApiError(message, status, code, safeDetails);
};

export const isCatalogApiError = (error: unknown): error is CatalogApiError => error instanceof CatalogApiError;
export const isCatalogValidationError = (error: unknown): error is CatalogValidationError => error instanceof CatalogValidationError;
export const isCatalogAuthenticationError = (error: unknown): error is CatalogAuthenticationError => error instanceof CatalogAuthenticationError;
export const isCatalogPermissionError = (error: unknown): error is CatalogPermissionError => error instanceof CatalogPermissionError;
export const isCatalogNotFoundError = (error: unknown): error is CatalogNotFoundError => error instanceof CatalogNotFoundError;
export const isCatalogConflictError = (error: unknown): error is CatalogConflictError => error instanceof CatalogConflictError;
export const isCatalogUnprocessableError = (error: unknown): error is CatalogUnprocessableError => error instanceof CatalogUnprocessableError;
export const isCatalogRateLimitError = (error: unknown): error is CatalogRateLimitError => error instanceof CatalogRateLimitError;
export const isCatalogServerError = (error: unknown): error is CatalogServerError => error instanceof CatalogServerError;
export const isCatalogNetworkError = (error: unknown): error is CatalogNetworkError => error instanceof CatalogNetworkError;
export const isCatalogCancelledError = (error: unknown): error is CatalogCancelledError => error instanceof CatalogCancelledError;

export const isCatalogSkuConflict = (error: unknown): error is CatalogConflictError => error instanceof CatalogConflictError && error.code === "catalog_sku_already_exists";
export const isCatalogSlugConflict = (error: unknown): error is CatalogConflictError => error instanceof CatalogConflictError && error.code === "catalog_slug_already_exists";
export const isCatalogBarcodeConflict = (error: unknown): error is CatalogConflictError => error instanceof CatalogConflictError && error.code === "catalog_barcode_already_exists";
export const isCatalogCategoryCycle = (error: unknown): error is CatalogConflictError => error instanceof CatalogConflictError && error.code === "catalog_category_cycle";
export const isCatalogCategoryHasChildren = (error: unknown): error is CatalogConflictError => error instanceof CatalogConflictError && error.code === "catalog_category_has_children";
export const isCatalogCategoryHasProducts = (error: unknown): error is CatalogConflictError => error instanceof CatalogConflictError && error.code === "catalog_category_has_products";
export const isCatalogProductHasVariants = (error: unknown): error is CatalogConflictError => error instanceof CatalogConflictError && error.code === "catalog_product_has_variants";
export const isCatalogProductReferenced = (error: unknown): error is CatalogConflictError => error instanceof CatalogConflictError && error.code === "catalog_product_referenced";
export const isCatalogUomInUse = (error: unknown): error is CatalogConflictError => error instanceof CatalogConflictError && error.code === "catalog_uom_in_use";
export const isCatalogImageLimitExceeded = (error: unknown): error is CatalogUnprocessableError => error instanceof CatalogUnprocessableError && error.code === "catalog_image_limit_exceeded";
export const isCatalogAttributeScopeMismatch = (error: unknown): error is CatalogUnprocessableError => error instanceof CatalogUnprocessableError && error.code === "catalog_attribute_scope_mismatch";
export const isCatalogAttributeRequired = (error: unknown): error is CatalogUnprocessableError => error instanceof CatalogUnprocessableError && error.code === "catalog_attribute_required";
export const isCatalogAttributeValueTypeMismatch = (error: unknown): error is CatalogUnprocessableError => error instanceof CatalogUnprocessableError && error.code === "catalog_attribute_value_type_mismatch";