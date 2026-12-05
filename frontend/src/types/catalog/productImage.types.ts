// frontend/src/types/catalog/productImage.types.ts

import type { ProductImageRole } from "./enums";
import type { ListQueryParams } from "./api.types";

export interface ProductImage {
    id: string;
    product: string;
    product_sku: string;
    variant: string | null;
    url: string;
    alt_text: string;
    role: ProductImageRole;
    display_order: number;
    is_primary: boolean;
    width: number;
    height: number;
    created_at: string;
    updated_at: string;
}

export interface ProductImageDetail extends ProductImage {
    file_size: number;
    checksum: string;
    metadata: Record<string, unknown> | null;
    created_by: string | null;
    updated_by: string | null;
}

export interface ProductImageCreatePayload {
    product: string;
    url: string;
    alt_text?: string;
    role?: ProductImageRole;
    variant?: string | null;
    display_order?: number;
    is_primary?: boolean;
    width?: number;
    height?: number;
    file_size?: number;
    checksum?: string;
    metadata?: Record<string, unknown> | null;
}

export interface ProductImageUpdatePayload {
    url?: string;
    alt_text?: string;
    role?: ProductImageRole;
    display_order?: number;
    is_primary?: boolean;
    width?: number;
    height?: number;
    file_size?: number;
    checksum?: string;
    metadata?: Record<string, unknown> | null;
}

export interface ProductImageFilters extends ListQueryParams {
    product?: string;
    product_sku?: string;
    variant?: string;
    role?: ProductImageRole;
    role_in?: string;
    is_primary?: boolean;
    has_checksum?: boolean;
    is_deleted?: boolean;
    created_after?: string;
    created_before?: string;
}