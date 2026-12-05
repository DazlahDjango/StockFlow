// frontend/src/store/catalog/selectors/productVariant.selectors.ts

import type { RootState } from "@/store/types";
import type { ProductVariant } from "@/types/catalog";
import { VariantStatus } from "@/types/catalog";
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

export const selectProductVariantState = (state: RootState) => state.catalog.productVariants;

export const selectProductVariants = (state: RootState) => selectItems(selectProductVariantState(state));

export const selectProductVariantCount = (state: RootState) => selectCount(selectProductVariantState(state));

export const selectProductVariantPage = (state: RootState) => selectPage(selectProductVariantState(state));

export const selectProductVariantPageSize = (state: RootState) => selectPageSize(selectProductVariantState(state));

export const selectProductVariantTotalPages = (state: RootState) => selectTotalPages(selectProductVariantState(state));

export const selectProductVariantNext = (state: RootState) => selectNext(selectProductVariantState(state));

export const selectProductVariantPrevious = (state: RootState) => selectPrevious(selectProductVariantState(state));

export const selectProductVariantHasNext = (state: RootState) => selectHasNext(selectProductVariantState(state));

export const selectProductVariantHasPrevious = (state: RootState) => selectHasPrevious(selectProductVariantState(state));

export const selectProductVariantLoading = (state: RootState) => selectLoading(selectProductVariantState(state));

export const selectProductVariantError = (state: RootState) => selectError(selectProductVariantState(state));

export const selectProductVariantHasError = (state: RootState) => selectHasError(selectProductVariantState(state));

export const selectProductVariantIsEmpty = (state: RootState) => selectIsEmpty(selectProductVariantState(state));

export const selectProductVariantLastFetchedAt = (state: RootState) => selectLastFetchedAt(selectProductVariantState(state));

export const selectProductVariantCreating = (state: RootState) => selectCreating(selectProductVariantState(state));

export const selectProductVariantUpdating = (state: RootState) => selectUpdating(selectProductVariantState(state));

export const selectProductVariantDeleting = (state: RootState) => selectDeleting(selectProductVariantState(state));

export const selectProductVariantActioning = (state: RootState) => selectProductVariantState(state).actioning;

export const selectProductVariantIsMutating = (state: RootState) => selectIsMutating(selectProductVariantState(state));

export const selectProductVariantSelected = (state: RootState) => selectProductVariantState(state).selected;

export const selectProductVariantById = (state: RootState, id: string): ProductVariant | null => selectById(selectProductVariants(state), id);

export const selectProductVariantBySku = (state: RootState, sku: string): ProductVariant | null => selectProductVariants(state).find((item) => item.sku === sku) ?? null;

export const selectProductVariantByBarcode = (state: RootState, barcode: string): ProductVariant | null => selectProductVariants(state).find((item) => item.barcode === barcode) ?? null;

export const selectProductVariantsByIds = (state: RootState, ids: string[]): ProductVariant[] => selectByIds(selectProductVariants(state), ids);

export const selectProductVariantsByProduct = (state: RootState, productId: string): ProductVariant[] => selectProductVariants(state).filter((item) => item.product === productId);

export const selectActiveProductVariants = (state: RootState): ProductVariant[] => selectProductVariants(state).filter((item) => item.status === VariantStatus.ACTIVE);

export const selectDefaultProductVariants = (state: RootState): ProductVariant[] => selectProductVariants(state).filter((item) => item.is_default);

export const selectStockTrackedProductVariants = (state: RootState): ProductVariant[] => selectProductVariants(state).filter((item) => item.is_stock_tracked);

export const selectDefaultVariantForProduct = (state: RootState, productId: string): ProductVariant | null => selectProductVariants(state).find((item) => item.product === productId && item.is_default) ?? null;

export const selectProductVariantOptions = (state: RootState) => selectProductVariants(state).map((item) => ({ value: item.id, label: `${item.name} (${item.sku})`, sku: item.sku, product: item.product }));