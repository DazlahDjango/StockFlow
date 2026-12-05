// frontend/src/types/catalog/category.types.ts

import type { CatalogStatus } from "./enums";
import type { ListQueryParams } from "./api.types";

export interface Category {
    id: string;
    name: string;
    slug: string;
    parent: string | null;
    path: string;
    depth: number;
    status: CatalogStatus;
    display_order: number;
    is_featured: boolean;
    created_at: string;
    updated_at: string;
}

export interface CategoryDetail extends Category {
    description: string;
    metadata: Record<string, unknown> | null;
    children_count?: number;
    product_count?: number;
    created_by: string | null;
    updated_by: string | null;
}

export interface CategoryTreeNode extends Category {
    children: CategoryTreeNode[];
}

export interface CategoryCreatePayload {
    name: string;
    slug?: string;
    description?: string;
    parent?: string | null;
    status?: CatalogStatus;
    display_order?: number;
    is_featured?: boolean;
    metadata?: Record<string, unknown> | null;
}

export interface CategoryUpdatePayload {
    name?: string;
    slug?: string;
    description?: string;
    parent?: string | null;
    status?: CatalogStatus;
    display_order?: number;
    is_featured?: boolean;
    metadata?: Record<string, unknown> | null;
}

export interface CategoryFilters extends ListQueryParams {
    status?: CatalogStatus;
    status_in?: string;
    parent?: string;
    parent_isnull?: boolean;
    root_only?: boolean;
    depth?: number;
    depth_min?: number;
    depth_max?: number;
    is_featured?: boolean;
    is_deleted?: boolean;
    created_after?: string;
    created_before?: string;
    updated_after?: string;
    updated_before?: string;
}