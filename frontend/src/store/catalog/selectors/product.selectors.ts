// frontend/src/store/catalog/selectors/product.selectors.ts

import type { RootState } from "@/store/types";
import type { Product } from "@/types/catalog";
import { CatalogStatus, ProductLifecycleStage } from "@/types/catalog";
import {
    selectById,
    selectByIds,
    selectCount,
    selectCreating,
    selectDeleting,
    selectError,
    selectHasError,
    selectHasNext,
    selectHasPrevious,
    selectIsEmpty,
    selectIsMutating,
    selectItems,
    selectLastFetchedAt,
    selectLoading,
    selectNext,
    selectPage,
    selectPageSize,
    selectPrevious,
    selectTotalPages,
    selectUpdating,
} from "./base.selectors";

export const selectProductState = (state: RootState) => state.catalog.products;

export const selectProducts = (state: RootState) => selectItems(selectProductState(state));

export const selectProductCount = (state: RootState) => selectCount(selectProductState(state));

export const selectProductPage = (state: RootState) => selectPage(selectProductState(state));

export const selectProductPageSize = (state: RootState) => selectPageSize(selectProductState(state));

export const selectProductTotalPages = (state: RootState) => selectTotalPages(selectProductState(state));

export const selectProductNext = (state: RootState) => selectNext(selectProductState(state));

export const selectProductPrevious = (state: RootState) => selectPrevious(selectProductState(state));

export const selectProductHasNext = (state: RootState) => selectHasNext(selectProductState(state));

export const selectProductHasPrevious = (state: RootState) => selectHasPrevious(selectProductState(state));

export const selectProductLoading = (state: RootState) => selectLoading(selectProductState(state));

export const selectProductError = (state: RootState) => selectError(selectProductState(state));

export const selectProductHasError = (state: RootState) => selectHasError(selectProductState(state));

export const selectProductIsEmpty = (state: RootState) => selectIsEmpty(selectProductState(state));

export const selectProductLastFetchedAt = (state: RootState) => selectLastFetchedAt(selectProductState(state));

export const selectProductCreating = (state: RootState) => selectCreating(selectProductState(state));

export const selectProductUpdating = (state: RootState) => selectUpdating(selectProductState(state));

export const selectProductDeleting = (state: RootState) => selectDeleting(selectProductState(state));

export const selectProductActioning = (state: RootState) => selectProductState(state).actioning;

export const selectProductIsMutating = (state: RootState) => selectIsMutating(selectProductState(state));

export const selectProductSelected = (state: RootState) => selectProductState(state).selected;

export const selectProductById = (state: RootState, id: string): Product | null => selectById(selectProducts(state), id);

export const selectProductBySku = (state: RootState, sku: string): Product | null => selectProducts(state).find((item) => item.sku === sku) ?? null;

export const selectProductBySlug = (state: RootState, slug: string): Product | null => selectProducts(state).find((item) => item.slug === slug) ?? null;

export const selectProductByBarcode = (state: RootState, barcode: string): Product | null => selectProducts(state).find((item) => item.barcode === barcode) ?? null;

export const selectProductsByIds = (state: RootState, ids: string[]): Product[] => selectByIds(selectProducts(state), ids);

export const selectActiveProducts = (state: RootState): Product[] => selectProducts(state).filter((item) => item.status === CatalogStatus.ACTIVE);

export const selectStockTrackedProducts = (state: RootState): Product[] => selectProducts(state).filter((item) => item.is_stock_tracked);

export const selectPurchasableProducts = (state: RootState): Product[] => selectProducts(state).filter((item) => item.is_purchasable);

export const selectSellableProducts = (state: RootState): Product[] => selectProducts(state).filter((item) => item.is_sellable);

export const selectFeaturedProducts = (state: RootState): Product[] => selectProducts(state).filter((item) => item.is_featured);

export const selectProductsByCategory = (state: RootState, categoryId: string): Product[] => selectProducts(state).filter((item) => item.category === categoryId);

export const selectProductsByLifecycleStage = (state: RootState, stage: ProductLifecycleStage): Product[] => selectProducts(state).filter((item) => item.lifecycle_stage === stage);

export const selectProductOptions = (state: RootState) => selectProducts(state).map((item) => ({ value: item.id, label: `${item.name} (${item.sku})`, sku: item.sku, category: item.category }));