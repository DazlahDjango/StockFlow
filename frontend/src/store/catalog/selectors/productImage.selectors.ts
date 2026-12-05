// frontend/src/store/catalog/selectors/productImage.selectors.ts

import type { RootState } from "@/store/types";
import type { ProductImage } from "@/types/catalog";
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

export const selectProductImageState = (state: RootState) => state.catalog.productImages;

export const selectProductImages = (state: RootState) => selectItems(selectProductImageState(state));

export const selectProductImageCount = (state: RootState) => selectCount(selectProductImageState(state));

export const selectProductImagePage = (state: RootState) => selectPage(selectProductImageState(state));

export const selectProductImagePageSize = (state: RootState) => selectPageSize(selectProductImageState(state));

export const selectProductImageTotalPages = (state: RootState) => selectTotalPages(selectProductImageState(state));

export const selectProductImageNext = (state: RootState) => selectNext(selectProductImageState(state));

export const selectProductImagePrevious = (state: RootState) => selectPrevious(selectProductImageState(state));

export const selectProductImageHasNext = (state: RootState) => selectHasNext(selectProductImageState(state));

export const selectProductImageHasPrevious = (state: RootState) => selectHasPrevious(selectProductImageState(state));

export const selectProductImageLoading = (state: RootState) => selectLoading(selectProductImageState(state));

export const selectProductImageError = (state: RootState) => selectError(selectProductImageState(state));

export const selectProductImageHasError = (state: RootState) => selectHasError(selectProductImageState(state));

export const selectProductImageIsEmpty = (state: RootState) => selectIsEmpty(selectProductImageState(state));

export const selectProductImageLastFetchedAt = (state: RootState) => selectLastFetchedAt(selectProductImageState(state));

export const selectProductImageCreating = (state: RootState) => selectCreating(selectProductImageState(state));

export const selectProductImageUpdating = (state: RootState) => selectUpdating(selectProductImageState(state));

export const selectProductImageDeleting = (state: RootState) => selectDeleting(selectProductImageState(state));

export const selectProductImageActioning = (state: RootState) => selectProductImageState(state).actioning;

export const selectProductImageIsMutating = (state: RootState) => selectIsMutating(selectProductImageState(state));

export const selectProductImageSelected = (state: RootState) => selectProductImageState(state).selected;

export const selectProductImageById = (state: RootState, id: string): ProductImage | null => selectById(selectProductImages(state), id);

export const selectProductImagesByIds = (state: RootState, ids: string[]): ProductImage[] => selectByIds(selectProductImages(state), ids);

export const selectProductImagesByProduct = (state: RootState, productId: string): ProductImage[] => selectProductImages(state).filter((item) => item.product === productId);

export const selectProductImagesByVariant = (state: RootState, variantId: string): ProductImage[] => selectProductImages(state).filter((item) => item.variant === variantId);

export const selectPrimaryImageForProduct = (state: RootState, productId: string): ProductImage | null => selectProductImages(state).find((item) => item.product === productId && item.is_primary) ?? null;

export const selectGalleryImagesForProduct = (state: RootState, productId: string): ProductImage[] => selectProductImages(state).filter((item) => item.product === productId && !item.is_primary).sort((a, b) => a.display_order - b.display_order);