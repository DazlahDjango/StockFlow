// frontend/src/services/reporting/errors.ts

export interface ReportingErrorDetail {
    field?: string;
    message: string;
    code?: string;
}

export class ReportingApiError extends Error {
    readonly status: number;
    readonly code: string;
    readonly details: ReportingErrorDetail[];

    constructor(message: string, status: number, code: string, details: ReportingErrorDetail[] = []) {
        super(message);
        this.name = "ReportingApiError";
        this.status = status;
        this.code = code;
        this.details = details;
    }
}

export class ReportingValidationError extends ReportingApiError {
    constructor(message: string, status: number, code: string, details: ReportingErrorDetail[] = []) {
        super(message, status, code, details);
        this.name = "ReportingValidationError";
    }
}

export class ReportingNotFoundError extends ReportingApiError {
    constructor(message: string, status: number, code: string, details: ReportingErrorDetail[] = []) {
        super(message, status, code, details);
        this.name = "ReportingNotFoundError";
    }
}

export class ReportingConflictError extends ReportingApiError {
    constructor(message: string, status: number, code: string, details: ReportingErrorDetail[] = []) {
        super(message, status, code, details);
        this.name = "ReportingConflictError";
    }
}

export class ReportingPermissionError extends ReportingApiError {
    constructor(message: string, status: number, code: string, details: ReportingErrorDetail[] = []) {
        super(message, status, code, details);
        this.name = "ReportingPermissionError";
    }
}

export class ReportingGoneError extends ReportingApiError {
    constructor(message: string, status: number, code: string, details: ReportingErrorDetail[] = []) {
        super(message, status, code, details);
        this.name = "ReportingGoneError";
    }
}

export class ReportingIntegrationError extends ReportingApiError {
    constructor(message: string, status: number, code: string, details: ReportingErrorDetail[] = []) {
        super(message, status, code, details);
        this.name = "ReportingIntegrationError";
    }
}

export class ReportingUnknownError extends ReportingApiError {
    constructor(message: string, status: number = 0, code: string = "reporting_unknown_error", details: ReportingErrorDetail[] = []) {
        super(message, status, code, details);
        this.name = "ReportingUnknownError";
    }
}

export const ReportingErrors = {
    isValidationError: (error: unknown): error is ReportingValidationError => error instanceof ReportingValidationError,
    isNotFoundError: (error: unknown): error is ReportingNotFoundError => error instanceof ReportingNotFoundError,
    isConflictError: (error: unknown): error is ReportingConflictError => error instanceof ReportingConflictError,
    isPermissionError: (error: unknown): error is ReportingPermissionError => error instanceof ReportingPermissionError,
    isGoneError: (error: unknown): error is ReportingGoneError => error instanceof ReportingGoneError,
    isIntegrationError: (error: unknown): error is ReportingIntegrationError => error instanceof ReportingIntegrationError,
    isReportingError: (error: unknown): error is ReportingApiError => error instanceof ReportingApiError,
} as const;