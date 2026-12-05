// frontend/src/store/catalog/selectors/productAttribute.selectors.ts

import type { RootState } from "@/store/types";
import type { ProductAttribute } from "@/types/catalog";
import { AttributeScope } from "@/types/catalog";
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

export const selectProductAttributeState = (state: RootState) => state.catalog.productAttributes;

export const selectProductAttributes = (state: RootState) => selectItems(selectProductAttributeState(state));

export const selectProductAttributeCount = (state: RootState) => selectCount(selectProductAttributeState(state));

export const selectProductAttributePage = (state: RootState) => selectPage(selectProductAttributeState(state));

export const selectProductAttributePageSize = (state: RootState) => selectPageSize(selectProductAttributeState(state));

export const selectProductAttributeTotalPages = (state: RootState) => selectTotalPages(selectProductAttributeState(state));

export const selectProductAttributeNext = (state: RootState) => selectNext(selectProductAttributeState(state));

export const selectProductAttributePrevious = (state: RootState) => selectPrevious(selectProductAttributeState(state));

export const selectProductAttributeHasNext = (state: RootState) => selectHasNext(selectProductAttributeState(state));

export const selectProductAttributeHasPrevious = (state: RootState) => selectHasPrevious(selectProductAttributeState(state));

export const selectProductAttributeLoading = (state: RootState) => selectLoading(selectProductAttributeState(state));

export const selectProductAttributeError = (state: RootState) => selectError(selectProductAttributeState(state));

export const selectProductAttributeHasError = (state: RootState) => selectHasError(selectProductAttributeState(state));

export const selectProductAttributeIsEmpty = (state: RootState) => selectIsEmpty(selectProductAttributeState(state));

export const selectProductAttributeLastFetchedAt = (state: RootState) => selectLastFetchedAt(selectProductAttributeState(state));

export const selectProductAttributeCreating = (state: RootState) => selectCreating(selectProductAttributeState(state));

export const selectProductAttributeUpdating = (state: RootState) => selectUpdating(selectProductAttributeState(state));

export const selectProductAttributeDeleting = (state: RootState) => selectDeleting(selectProductAttributeState(state));

export const selectProductAttributeIsMutating = (state: RootState) => selectIsMutating(selectProductAttributeState(state));

export const selectProductAttributeSelected = (state: RootState) => selectProductAttributeState(state).selected;

export const selectProductAttributeById = (state: RootState, id: string): ProductAttribute | null => selectById(selectProductAttributes(state), id);

export const selectProductAttributeByCode = (state: RootState, code: string): ProductAttribute | null => selectProductAttributes(state).find((item) => item.code === code) ?? null;

export const selectRequiredProductAttributes = (state: RootState): ProductAttribute[] => selectProductAttributes(state).filter((item) => item.is_required);

export const selectFilterableProductAttributes = (state: RootState): ProductAttribute[] => selectProductAttributes(state).filter((item) => item.is_filterable);

export const selectVariantDefiningProductAttributes = (state: RootState): ProductAttribute[] => selectProductAttributes(state).filter((item) => item.is_variant_defining);

export const selectVariantScopedAttributes = (state: RootState): ProductAttribute[] => selectProductAttributes(state).filter((item) => item.scope === AttributeScope.VARIANT || item.scope === AttributeScope.BOTH);

export const selectProductScopedAttributes = (state: RootState): ProductAttribute[] => selectProductAttributes(state).filter((item) => item.scope === AttributeScope.PRODUCT || item.scope === AttributeScope.BOTH);

export const selectProductAttributeOptions = (state: RootState) => selectProductAttributes(state).map((item) => ({ value: item.id, label: item.name, code: item.code, value_type: item.value_type, scope: item.scope }));