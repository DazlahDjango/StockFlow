// frontend/src/store/catalog/types.ts

import type { Category, Product, ProductAttribute, ProductAttributeValue, ProductImage, ProductVariant, UnitOfMeasure } from "@/types/catalog";
import type { CatalogApiError } from "@/services/catalog";

export interface PaginatedState<T> {
    items: T[];
    count: number;
    page: number;
    pageSize: number;
    totalPages: number;
    next: string | null;
    previous: string | null;
    loading: boolean;
    error: CatalogApiError | null;
    lastFetchedAt: number | null;
}

export interface EntityState<T> {
    byId: Record<string, T>;
    allIds: string[];
    loading: boolean;
    error: CatalogApiError | null;
    lastFetchedAt: number | null;
}

export interface MutationState {
    creating: boolean;
    updating: boolean;
    deleting: boolean;
    actioning: boolean;
    error: CatalogApiError | null;
}

export interface CatalogState {
    categories: PaginatedState<Category> & { selected: Category | null } & MutationState;
    unitsOfMeasure: PaginatedState<UnitOfMeasure> & { selected: UnitOfMeasure | null } & MutationState;
    products: PaginatedState<Product> & { selected: Product | null } & MutationState;
    productAttributes: PaginatedState<ProductAttribute> & { selected: ProductAttribute | null } & MutationState;
    productAttributeValues: PaginatedState<ProductAttributeValue> & { selected: ProductAttributeValue | null } & MutationState;
    productVariants: PaginatedState<ProductVariant> & { selected: ProductVariant | null } & MutationState;
    productImages: PaginatedState<ProductImage> & { selected: ProductImage | null } & MutationState;
}

export const createPaginatedState = <T>(): PaginatedState<T> => ({
    items: [],
    count: 0,
    page: 1,
    pageSize: 25,
    totalPages: 0,
    next: null,
    previous: null,
    loading: false,
    error: null,
    lastFetchedAt: null,
});

export const createMutationState = (): MutationState => ({
    creating: false,
    updating: false,
    deleting: false,
    actioning: false,
    error: null,
});