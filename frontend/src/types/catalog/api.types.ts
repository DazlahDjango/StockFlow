// frontend/src/types/catalog/api.types.ts

export interface ApiErrorDetail {
    code: string;
    message: string;
    status: number;
    details?: Record<string, unknown> | unknown[];
}

export interface ApiErrorEnvelope {
    error: ApiErrorDetail;
}

export interface ApiEnvelope<T> {
    data: T;
}

export interface PageNumberPaginationMeta {
    count: number;
    num_pages: number;
    page: number;
    page_size: number;
    next: string | null;
    previous: string | null;
}

export interface PaginatedResponse<T> {
    count: number;
    num_pages: number;
    page: number;
    page_size: number;
    next: string | null;
    previous: string | null;
    results: T[];
}

export interface ListQueryParams {
    page?: number;
    page_size?: number;
    ordering?: string;
    search?: string;
}

export interface LifecycleActionResponse {
    id: string;
    status: string;
    updated_at: string;
}