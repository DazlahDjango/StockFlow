export interface InventoryErrorDetail {
    field?: string;
    message: string;
    code?: string;
}

export class InventoryApiError extends Error {
    readonly status: number;
    readonly code: string;
    readonly details: InventoryErrorDetail[];

    constructor(message: string, status: number, code: string, details: InventoryErrorDetail[] = []) {
        super(message);
        this.name = "InventoryApiError";
        this.status = status;
        this.code = code;
        this.details = details;
    }
}

export class InventoryValidationError extends InventoryApiError {
    constructor(message: string, status: number, code: string, details: InventoryErrorDetail[] = []) {
        super(message, status, code, details);
        this.name = "InventoryValidationError";
    }
}

export class InventoryNotFoundError extends InventoryApiError {
    constructor(message: string, status: number, code: string, details: InventoryErrorDetail[] = []) {
        super(message, status, code, details);
        this.name = "InventoryNotFoundError";
    }
}

export class InventoryConflictError extends InventoryApiError {
    constructor(message: string, status: number, code: string, details: InventoryErrorDetail[] = []) {
        super(message, status, code, details);
        this.name = "InventoryConflictError";
    }
}

export class InventoryPermissionError extends InventoryApiError {
    constructor(message: string, status: number, code: string, details: InventoryErrorDetail[] = []) {
        super(message, status, code, details);
        this.name = "InventoryPermissionError";
    }
}

export class InventoryIntegrationError extends InventoryApiError {
    constructor(message: string, status: number, code: string, details: InventoryErrorDetail[] = []) {
        super(message, status, code, details);
        this.name = "InventoryIntegrationError";
    }
}

export class InventoryUnknownError extends InventoryApiError {
    constructor(message: string, status: number = 0, code: string = "inventory_unknown_error", details: InventoryErrorDetail[] = []) {
        super(message, status, code, details);
        this.name = "InventoryUnknownError";
    }
}

export const InventoryErrors = {
    isValidationError: (error: unknown): error is InventoryValidationError => error instanceof InventoryValidationError,
    isNotFoundError: (error: unknown): error is InventoryNotFoundError => error instanceof InventoryNotFoundError,
    isConflictError: (error: unknown): error is InventoryConflictError => error instanceof InventoryConflictError,
    isPermissionError: (error: unknown): error is InventoryPermissionError => error instanceof InventoryPermissionError,
    isIntegrationError: (error: unknown): error is InventoryIntegrationError => error instanceof InventoryIntegrationError,
    isInventoryError: (error: unknown): error is InventoryApiError => error instanceof InventoryApiError,
} as const;