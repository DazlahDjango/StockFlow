// frontend/src/types/catalog/productAttribute.types.ts

import type { AttributeScope, AttributeValueType, CatalogStatus } from "./enums";
import type { ListQueryParams } from "./api.types";

export interface ProductAttribute {
    id: string;
    name: string;
    code: string;
    scope: AttributeScope;
    value_type: AttributeValueType;
    status: CatalogStatus;
    is_required: boolean;
    is_filterable: boolean;
    is_variant_defining: boolean;
    display_order: number;
    created_at: string;
    updated_at: string;
}

export interface ProductAttributeDetail extends ProductAttribute {
    description: string;
    default_value: string;
    allowed_values: unknown[] | null;
    validation_rules: Record<string, unknown> | null;
    metadata: Record<string, unknown> | null;
    created_by: string | null;
    updated_by: string | null;
}

export interface ProductAttributeCreatePayload {
    name: string;
    code: string;
    description?: string;
    scope?: AttributeScope;
    value_type: AttributeValueType;
    status?: CatalogStatus;
    is_required?: boolean;
    is_filterable?: boolean;
    is_variant_defining?: boolean;
    display_order?: number;
    default_value?: string;
    allowed_values?: unknown[] | null;
    validation_rules?: Record<string, unknown> | null;
    metadata?: Record<string, unknown> | null;
}

export interface ProductAttributeUpdatePayload {
    name?: string;
    code?: string;
    description?: string;
    scope?: AttributeScope;
    value_type?: AttributeValueType;
    status?: CatalogStatus;
    is_required?: boolean;
    is_filterable?: boolean;
    is_variant_defining?: boolean;
    display_order?: number;
    default_value?: string;
    allowed_values?: unknown[] | null;
    validation_rules?: Record<string, unknown> | null;
    metadata?: Record<string, unknown> | null;
}

export interface ProductAttributeFilters extends ListQueryParams {
    code?: string;
    code_in?: string;
    scope?: AttributeScope;
    scope_in?: string;
    value_type?: AttributeValueType;
    value_type_in?: string;
    status?: CatalogStatus;
    status_in?: string;
    is_required?: boolean;
    is_filterable?: boolean;
    is_variant_defining?: boolean;
    is_deleted?: boolean;
    created_after?: string;
    created_before?: string;
    updated_after?: string;
    updated_before?: string;
}

export interface ProductAttributeValue {
    id: string;
    attribute: string;
    attribute_code: string;
    attribute_name: string;
    product: string | null;
    variant: string | null;
    value_text: string;
    value_number: string | null;
    value_boolean: boolean | null;
    value_date: string | null;
    value_datetime: string | null;
    display_order: number;
    created_at: string;
    updated_at: string;
}

export interface ProductAttributeValueDetail extends ProductAttributeValue {
    value_json: unknown | null;
    metadata: Record<string, unknown> | null;
    created_by: string | null;
    updated_by: string | null;
}

export interface ProductAttributeValueCreatePayload {
    attribute: string;
    product?: string | null;
    variant?: string | null;
    value_text?: string;
    value_number?: string | null;
    value_boolean?: boolean | null;
    value_date?: string | null;
    value_datetime?: string | null;
    value_json?: unknown | null;
    display_order?: number;
    metadata?: Record<string, unknown> | null;
}

export interface ProductAttributeValueUpdatePayload {
    value_text?: string;
    value_number?: string | null;
    value_boolean?: boolean | null;
    value_date?: string | null;
    value_datetime?: string | null;
    value_json?: unknown | null;
    display_order?: number;
    metadata?: Record<string, unknown> | null;
}

export interface ProductAttributeValueFilters extends ListQueryParams {
    attribute?: string;
    attribute_code?: string;
    product?: string;
    product_sku?: string;
    variant?: string;
    variant_sku?: string;
    value_text?: string;
    value_number_min?: number;
    value_number_max?: number;
    value_boolean?: boolean;
    value_date_from?: string;
    value_date_to?: string;
    is_deleted?: boolean;
}