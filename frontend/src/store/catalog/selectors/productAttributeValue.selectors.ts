// frontend/src/store/catalog/selectors/productAttributeValue.selectors.ts

import type { RootState } from "@/store/types";
import type { ProductAttributeValue } from "@/types/catalog";
import {
    selectById,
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

export const selectProductAttributeValueState = (state: RootState) => state.catalog.productAttributeValues;

export const selectProductAttributeValues = (state: RootState) => selectItems(selectProductAttributeValueState(state));

export const selectProductAttributeValueCount = (state: RootState) => selectCount(selectProductAttributeValueState(state));

export const selectProductAttributeValuePage = (state: RootState) => selectPage(selectProductAttributeValueState(state));

export const selectProductAttributeValuePageSize = (state: RootState) => selectPageSize(selectProductAttributeValueState(state));

export const selectProductAttributeValueTotalPages = (state: RootState) => selectTotalPages(selectProductAttributeValueState(state));

export const selectProductAttributeValueNext = (state: RootState) => selectNext(selectProductAttributeValueState(state));

export const selectProductAttributeValuePrevious = (state: RootState) => selectPrevious(selectProductAttributeValueState(state));

export const selectProductAttributeValueHasNext = (state: RootState) => selectHasNext(selectProductAttributeValueState(state));

export const selectProductAttributeValueHasPrevious = (state: RootState) => selectHasPrevious(selectProductAttributeValueState(state));

export const selectProductAttributeValueLoading = (state: RootState) => selectLoading(selectProductAttributeValueState(state));

export const selectProductAttributeValueError = (state: RootState) => selectError(selectProductAttributeValueState(state));

export const selectProductAttributeValueHasError = (state: RootState) => selectHasError(selectProductAttributeValueState(state));

export const selectProductAttributeValueIsEmpty = (state: RootState) => selectIsEmpty(selectProductAttributeValueState(state));

export const selectProductAttributeValueLastFetchedAt = (state: RootState) => selectLastFetchedAt(selectProductAttributeValueState(state));

export const selectProductAttributeValueCreating = (state: RootState) => selectCreating(selectProductAttributeValueState(state));

export const selectProductAttributeValueUpdating = (state: RootState) => selectUpdating(selectProductAttributeValueState(state));

export const selectProductAttributeValueDeleting = (state: RootState) => selectDeleting(selectProductAttributeValueState(state));

export const selectProductAttributeValueIsMutating = (state: RootState) => selectIsMutating(selectProductAttributeValueState(state));

export const selectProductAttributeValueSelected = (state: RootState) => selectProductAttributeValueState(state).selected;

export const selectProductAttributeValueById = (state: RootState, id: string): ProductAttributeValue | null => selectById(selectProductAttributeValues(state), id);

export const selectAttributeValuesByAttribute = (state: RootState, attributeId: string): ProductAttributeValue[] => selectProductAttributeValues(state).filter((item) => item.attribute === attributeId);

export const selectAttributeValuesByProduct = (state: RootState, productId: string): ProductAttributeValue[] => selectProductAttributeValues(state).filter((item) => item.product === productId);

export const selectAttributeValuesByVariant = (state: RootState, variantId: string): ProductAttributeValue[] => selectProductAttributeValues(state).filter((item) => item.variant === variantId);

export const selectAttributeValueByCodeForProduct = (state: RootState, productId: string, attributeCode: string): ProductAttributeValue | null => selectProductAttributeValues(state).find((item) => item.product === productId && item.attribute_code === attributeCode) ?? null;

export const selectAttributeValueByCodeForVariant = (state: RootState, variantId: string, attributeCode: string): ProductAttributeValue | null => selectProductAttributeValues(state).find((item) => item.variant === variantId && item.attribute_code === attributeCode) ?? null;