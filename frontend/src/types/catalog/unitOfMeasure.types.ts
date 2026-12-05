// frontend/src/types/catalog/unitOfMeasure.types.ts

import type { CatalogStatus, UnitOfMeasureType } from "./enums";
import type { ListQueryParams } from "./api.types";

export interface UnitOfMeasure {
    id: string;
    name: string;
    code: string;
    symbol: string;
    uom_type: UnitOfMeasureType;
    status: CatalogStatus;
    is_base_unit: boolean;
    is_default: boolean;
    precision: number;
    display_order: number;
    created_at: string;
    updated_at: string;
}

export interface UnitOfMeasureDetail extends UnitOfMeasure {
    conversion_factor: string;
    metadata: Record<string, unknown> | null;
    created_by: string | null;
    updated_by: string | null;
}

export interface UnitOfMeasureCreatePayload {
    name: string;
    code: string;
    symbol?: string;
    uom_type?: UnitOfMeasureType;
    status?: CatalogStatus;
    is_base_unit?: boolean;
    is_default?: boolean;
    conversion_factor?: string;
    precision?: number;
    display_order?: number;
    metadata?: Record<string, unknown> | null;
}

export interface UnitOfMeasureUpdatePayload {
    name?: string;
    code?: string;
    symbol?: string;
    uom_type?: UnitOfMeasureType;
    status?: CatalogStatus;
    is_base_unit?: boolean;
    is_default?: boolean;
    conversion_factor?: string;
    precision?: number;
    display_order?: number;
    metadata?: Record<string, unknown> | null;
}

export interface UnitOfMeasureFilters extends ListQueryParams {
    code?: string;
    code_in?: string;
    uom_type?: UnitOfMeasureType;
    uom_type_in?: string;
    status?: CatalogStatus;
    status_in?: string;
    is_base_unit?: boolean;
    is_default?: boolean;
    is_deleted?: boolean;
    created_after?: string;
    created_before?: string;
    updated_after?: string;
    updated_before?: string;
}