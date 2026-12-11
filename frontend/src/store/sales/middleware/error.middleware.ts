// frontend/src/store/sales/middleware/error.middleware.ts

import type { Middleware } from "@reduxjs/toolkit";
import { isRejected } from "@reduxjs/toolkit";
import { SalesApiError, SalesCancelledError } from "@/services/sales";

export const salesErrorMiddleware: Middleware = () => (next) => (action) => {
    if (isRejected(action)) {
        if (action.error.name === "AbortError" || action.error.name === "CanceledError") {
            return next(action);
        }
        const error = action.error;
        const isSalesAction = typeof action.type === "string" && action.type.startsWith("sales/");
        if (isSalesAction) {
            const message = error.message ?? "An unexpected sales error occurred.";
            console.error(`[Sales API Error] ${action.type}:`, message);
        }
    }
    return next(action);
};

export const classifySalesError = (error: unknown): { message: string; code: string; status: number } => {
    if (error instanceof SalesCancelledError) return { message: "Request was cancelled.", code: "cancelled", status: 0 };
    if (error instanceof SalesApiError) return { message: error.message, code: error.code, status: error.status };
    if (error instanceof Error) return { message: error.message, code: "unexpected_error", status: 0 };
    return { message: "An unexpected error occurred.", code: "unknown_error", status: 0 };
};