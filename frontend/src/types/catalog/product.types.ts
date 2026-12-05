// frontend/src/types/catalog/product.types.ts

import type { CatalogStatus, ProductLifecycleStage, ProductType } from "./enums";
import type { ListQueryParams } from "./api.types";

export interface Product {
    id: string;
    name: string;
    slug: string;
    sku: string;
    barcode: string;
    category: string | null;
    category_name: string | null;
    unit_of_measure: string | null;
    unit_of_measure_code: string | null;
    product_type: ProductType;
    status: CatalogStatus;
    lifecycle_stage: ProductLifecycleStage;
    is_stock_tracked: boolean;
    is_purchasable: boolean;
    is_sellable: boolean;
    is_featured: boolean;
    cost_price: string;
    sell_price: string;
    currency: string;
    created_at: string;
    updated_at: string;
}

export interface ProductDetail extends Product {
    short_description: string;
    description: string;
    low_stock_threshold: string;
    reorder_point: string;
    reorder_quantity: string;
    weight: string;
    length: string;
    width: string;
    height: string;
    tags: string[] | null;
    metadata: Record<string, unknown> | null;
    variant_count?: number;
    image_count?: number;
    attribute_count?: number;
    created_by: string | null;
    updated_by: string | null;
}

export interface ProductCreatePayload {
    name: string;
    sku: string;
    slug?: string;
    barcode?: string;
    short_description?: string;
    description?: string;
    category?: string | null;
    unit_of_measure?: string | null;
    product_type?: ProductType;
    status?: CatalogStatus;
    lifecycle_stage?: ProductLifecycleStage;
    is_stock_tracked?: boolean;
    is_purchasable?: boolean;
    is_sellable?: boolean;
    is_featured?: boolean;
    low_stock_threshold?: string;
    reorder_point?: string;
    reorder_quantity?: string;
    cost_price?: string;
    sell_price?: string;
    currency?: string;
    weight?: string;
    length?: string;
    width?: string;
    height?: string;
    tags?: string[] | null;
    metadata?: Record<string, unknown> | null;
}

export interface ProductUpdatePayload {
    name?: string;
    sku?: string;
    slug?: string;
    barcode?: string;
    short_description?: string;
    description?: string;
    category?: string | null;
    unit_of_measure?: string | null;
    product_type?: ProductType;
    status?: CatalogStatus;
    lifecycle_stage?: ProductLifecycleStage;
    is_stock_tracked?: boolean;
    is_purchasable?: boolean;
    is_sellable?: boolean;
    is_featured?: boolean;
    low_stock_threshold?: string;
    reorder_point?: string;
    reorder_quantity?: string;
    cost_price?: string;
    sell_price?: string;
    currency?: string;
    weight?: string;
    length?: string;
    width?: string;
    height?: string;
    tags?: string[] | null;
    metadata?: Record<string, unknown> | null;
}

export interface ProductFilters extends ListQueryParams {
    sku?: string;
    sku_in?: string;
    slug?: string;
    barcode?: string;
    category?: string;
    category_in?: string;
    category_isnull?: boolean;
    unit_of_measure?: string;
    product_type?: ProductType;
    product_type_in?: string;
    status?: CatalogStatus;
    status_in?: string;
    lifecycle_stage?: ProductLifecycleStage;
    lifecycle_stage_in?: string;
    is_stock_tracked?: boolean;
    is_purchasable?: boolean;
    is_sellable?: boolean;
    is_featured?: boolean;
    is_deleted?: boolean;
    cost_price_min?: number;
    cost_price_max?: number;
    sell_price_min?: number;
    sell_price_max?: number;
    currency?: string;
    created_after?: string;
    created_before?: string;
    updated_after?: string;
    updated_before?: string;
}