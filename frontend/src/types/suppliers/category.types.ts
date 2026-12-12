// frontend/src/types/suppliers/category.types.ts

export interface SupplierCategory {
    id: number;
    tenant_id: string;
    name: string;
    slug: string;
    description: string;
    parent_id: number | null;
    is_active: boolean;
    sort_order: number;
    metadata: Record<string, unknown>;
    created_by_id: string | null;
    updated_by_id: string | null;
    created_at: string;
    updated_at: string;
    is_deleted: boolean;
    deleted_at: string | null;
    deleted_by_id: string | null;
}

export interface SupplierCategoryListItem {
    id: number;
    tenant_id: string;
    name: string;
    slug: string;
    parent_id: number | null;
    is_active: boolean;
    sort_order: number;
    created_at: string;
    updated_at: string;
}

export interface SupplierCategoryTreeNode {
    category: SupplierCategory;
    children: SupplierCategoryTreeNode[];
}

export interface SupplierCategoryCreatePayload {
    name: string;
    slug?: string;
    description?: string;
    parent_id?: number | null;
    is_active?: boolean;
    sort_order?: number;
}

export interface SupplierCategoryUpdatePayload extends Partial<SupplierCategoryCreatePayload> { }

export interface SupplierCategoryMovePayload {
    parent_id?: number | null;
}