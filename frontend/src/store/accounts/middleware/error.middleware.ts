import type { Middleware } from "@reduxjs/toolkit";
import { ApiError, isAuthenticationError } from "@/services/accounts/errors";
import { clearAuthData } from "../slices/auth.slice";

export const errorMiddleware: Middleware = (store) => (next) => (action: any) => {
    const result = next(action);

    // Check if this is a rejected thunk (RTK adds 'rejected' to the type string)
    if (action.type && action.type.endsWith("/rejected")) {
        const error = action.payload;

        if (error instanceof ApiError) {
            // 1. Fatal Auth Error -> Force logout
            if (isAuthenticationError(error)) {
                store.dispatch(clearAuthData());
                // TODO: Optional - redirect to login here using a router or window.location
            }

            // 2. Global Error Handling (e.g., Toast/Notification)
            // This is the single place where all API errors bubble up.
            // console.error(`[API Error] ${action.type}:`, error.message);
        }
    }

    return result;
};