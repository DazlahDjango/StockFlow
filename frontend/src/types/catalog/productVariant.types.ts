// frontend/src/types/catalog/productVariant.types.ts

import type { VariantStatus } from "./enums";
import type { ListQueryParams } from "./api.types";

export interface ProductVariant {
    id: string;
    product: string;
    product_sku: string;
    name: string;
    sku: string;
    barcode: string;
    status: VariantStatus;
    is_default: boolean;
    is_stock_tracked: boolean;
    cost_price: string;
    sell_price: string;
    display_order: number;
    created_at: string;
    updated_at: string;
}

export interface ProductVariantDetail extends ProductVariant {
    weight: string;
    length: string;
    width: string;
    height: string;
    attributes: Record<string, unknown> | null;
    metadata: Record<string, unknown> | null;
    created_by: string | null;
    updated_by: string | null;
}

export interface ProductVariantCreatePayload {
    product: string;
    name: string;
    sku: string;
    barcode?: string;
    status?: VariantStatus;
    is_default?: boolean;
    is_stock_tracked?: boolean;
    cost_price?: string;
    sell_price?: string;
    weight?: string;
    length?: string;
    width?: string;
    height?: string;
    display_order?: number;
    attributes?: Record<string, unknown> | null;
    metadata?: Record<string, unknown> | null;
}

export interface ProductVariantUpdatePayload {
    name?: string;
    sku?: string;
    barcode?: string;
    status?: VariantStatus;
    is_default?: boolean;
    is_stock_tracked?: boolean;
    cost_price?: string;
    sell_price?: string;
    weight?: string;
    length?: string;
    width?: string;
    height?: string;
    display_order?: number;
    attributes?: Record<string, unknown> | null;
    metadata?: Record<string, unknown> | null;
}

export interface ProductVariantFilters extends ListQueryParams {
    product?: string;
    product_sku?: string;
    sku?: string;
    sku_in?: string;
    barcode?: string;
    status?: VariantStatus;
    status_in?: string;
    is_default?: boolean;
    is_stock_tracked?: boolean;
    is_deleted?: boolean;
    cost_price_min?: number;
    cost_price_max?: number;
    sell_price_min?: number;
    sell_price_max?: number;
    created_after?: string;
    created_before?: string;
    updated_after?: string;
    updated_before?: string;
}