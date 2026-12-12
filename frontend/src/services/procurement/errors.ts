export interface ProcurementErrorDetail {
    field?: string;
    message: string;
    code?: string;
}

export class ProcurementApiError extends Error {
    readonly status: number;
    readonly code: string;
    readonly details: ProcurementErrorDetail[];

    constructor(message: string, status: number, code: string, details: ProcurementErrorDetail[] = []) {
        super(message);
        this.name = "ProcurementApiError";
        this.status = status;
        this.code = code;
        this.details = details;
    }
}

export class ProcurementValidationError extends ProcurementApiError {
    constructor(message: string, status: number, code: string, details: ProcurementErrorDetail[] = []) {
        super(message, status, code, details);
        this.name = "ProcurementValidationError";
    }
}

export class ProcurementNotFoundError extends ProcurementApiError {
    constructor(message: string, status: number, code: string, details: ProcurementErrorDetail[] = []) {
        super(message, status, code, details);
        this.name = "ProcurementNotFoundError";
    }
}

export class ProcurementConflictError extends ProcurementApiError {
    constructor(message: string, status: number, code: string, details: ProcurementErrorDetail[] = []) {
        super(message, status, code, details);
        this.name = "ProcurementConflictError";
    }
}

export class ProcurementPermissionError extends ProcurementApiError {
    constructor(message: string, status: number, code: string, details: ProcurementErrorDetail[] = []) {
        super(message, status, code, details);
        this.name = "ProcurementPermissionError";
    }
}

export class ProcurementIntegrationError extends ProcurementApiError {
    constructor(message: string, status: number, code: string, details: ProcurementErrorDetail[] = []) {
        super(message, status, code, details);
        this.name = "ProcurementIntegrationError";
    }
}

export class ProcurementUnknownError extends ProcurementApiError {
    constructor(message: string, status: number = 0, code: string = "procurement_unknown_error", details: ProcurementErrorDetail[] = []) {
        super(message, status, code, details);
        this.name = "ProcurementUnknownError";
    }
}

export const ProcurementErrors = {
    isValidationError: (error: unknown): error is ProcurementValidationError => error instanceof ProcurementValidationError,
    isNotFoundError: (error: unknown): error is ProcurementNotFoundError => error instanceof ProcurementNotFoundError,
    isConflictError: (error: unknown): error is ProcurementConflictError => error instanceof ProcurementConflictError,
    isPermissionError: (error: unknown): error is ProcurementPermissionError => error instanceof ProcurementPermissionError,
    isIntegrationError: (error: unknown): error is ProcurementIntegrationError => error instanceof ProcurementIntegrationError,
    isProcurementError: (error: unknown): error is ProcurementApiError => error instanceof ProcurementApiError,
} as const;