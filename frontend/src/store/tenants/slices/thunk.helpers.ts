import { isAxiosError } from "axios";

export type AsyncStatus = "idle" | "loading" | "success" | "error";

export const normalizeError = (error: unknown): string => {
    if (isAxiosError(error)) {
        const payload = error.response?.data as { message?: string; detail?: string; code?: string } | undefined;
        if (payload?.message) return payload.message;
        if (payload?.detail) return payload.detail;
        if (payload?.code) return payload.code;
        return error.message;
    }
    if (error instanceof Error) return error.message;
    return "Unexpected error";
};

export const initialAsync = { status: "idle" as AsyncStatus, error: null as string | null };