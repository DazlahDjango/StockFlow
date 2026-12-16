// frontend/src/store/reporting/middleware/reporting.middleware.ts

import type { Middleware } from "@reduxjs/toolkit";
import { ReportingErrors } from "@/services/reporting";

const REPORTING_ERROR_CODES = new Set<string>([
    "reporting_validation_error",
    "reporting_not_found",
    "reporting_conflict",
    "reporting_permission_denied",
    "reporting_gone",
    "reporting_integration_error",
    "reporting_unknown_error",
]);

interface ReportingErrorPayload {
    message?: string;
    code?: string;
    status?: number;
}

const extractErrorPayload = (payload: unknown): ReportingErrorPayload => {
    if (payload && typeof payload === "object") {
        const candidate = payload as ReportingErrorPayload;
        return { message: candidate.message, code: candidate.code, status: candidate.status };
    }
    if (typeof payload === "string") {
        return { message: payload };
    }
    return {};
};

const isReportingErrorAction = (action: { type?: string; error?: unknown; payload?: unknown }): boolean => {
    if (!action.type || !action.type.startsWith("reporting/")) return false;
    if (action.type.endsWith("/rejected")) return true;
    if (action.error && typeof action.error === "object") return true;
    const payload = extractErrorPayload(action.payload);
    return Boolean(payload.code && REPORTING_ERROR_CODES.has(payload.code));
};

const extractErrorMessage = (payload: unknown, fallback: string): string => {
    const { message, code } = extractErrorPayload(payload);
    if (message && message.length > 0) return message;
    if (code === "reporting_permission_denied") return "You do not have permission to perform this reporting action.";
    if (code === "reporting_not_found") return "The requested reporting resource was not found.";
    if (code === "reporting_conflict") return "The reporting resource conflicts with an existing record.";
    if (code === "reporting_gone") return "The requested export has expired and is no longer available.";
    if (code === "reporting_integration_error") return "A reporting dependency is temporarily unavailable.";
    return fallback;
};

const isDevelopment = import.meta.env.VITE_APP_ENV === "development";

export const reportingMiddleware: Middleware = () => (next) => (action) => {
    const result = next(action);
    if (!action || typeof action !== "object" || !isReportingErrorAction(action as { type?: string })) return result;
    const typed = action as { type: string; payload?: unknown; error?: unknown };
    const payload = typed.payload ?? typed.error;
    const message = extractErrorMessage(payload, "Reporting request failed.");
    if (typeof window !== "undefined") {
        window.dispatchEvent(new CustomEvent("reporting:error", { detail: { type: typed.type, message, payload } }));
    }
    if (isDevelopment) console.error(`[reporting] ${typed.type}: ${message}`);
    return result;
};

export const isReportingPermissionAction = (action: unknown): boolean => {
    if (!action || typeof action !== "object") return false;
    const payload = extractErrorPayload((action as { payload?: unknown }).payload);
    return payload.code === "reporting_permission_denied";
};

export const isReportingNotFoundAction = (action: unknown): boolean => {
    if (!action || typeof action !== "object") return false;
    const payload = extractErrorPayload((action as { payload?: unknown }).payload);
    return payload.code === "reporting_not_found";
};

export const reportingErrorClassifier = (error: unknown): "permission" | "not_found" | "conflict" | "gone" | "integration" | "unknown" => {
    if (ReportingErrors.isPermissionError(error)) return "permission";
    if (ReportingErrors.isNotFoundError(error)) return "not_found";
    if (ReportingErrors.isConflictError(error)) return "conflict";
    if (ReportingErrors.isGoneError(error)) return "gone";
    if (ReportingErrors.isIntegrationError(error)) return "integration";
    return "unknown";
};