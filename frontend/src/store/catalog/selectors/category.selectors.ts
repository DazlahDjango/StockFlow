// frontend/src/store/catalog/selectors/category.selectors.ts

import type { RootState } from "@/store/types";
import type { Category } from "@/types/catalog";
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

export const selectCategoryState = (state: RootState) => state.catalog.categories;

export const selectCategories = (state: RootState) => selectItems(selectCategoryState(state));

export const selectCategoryCount = (state: RootState) => selectCount(selectCategoryState(state));

export const selectCategoryPage = (state: RootState) => selectPage(selectCategoryState(state));

export const selectCategoryPageSize = (state: RootState) => selectPageSize(selectCategoryState(state));

export const selectCategoryTotalPages = (state: RootState) => selectTotalPages(selectCategoryState(state));

export const selectCategoryNext = (state: RootState) => selectNext(selectCategoryState(state));

export const selectCategoryPrevious = (state: RootState) => selectPrevious(selectCategoryState(state));

export const selectCategoryHasNext = (state: RootState) => selectHasNext(selectCategoryState(state));

export const selectCategoryHasPrevious = (state: RootState) => selectHasPrevious(selectCategoryState(state));

export const selectCategoryLoading = (state: RootState) => selectLoading(selectCategoryState(state));

export const selectCategoryError = (state: RootState) => selectError(selectCategoryState(state));

export const selectCategoryHasError = (state: RootState) => selectHasError(selectCategoryState(state));

export const selectCategoryIsEmpty = (state: RootState) => selectIsEmpty(selectCategoryState(state));

export const selectCategoryLastFetchedAt = (state: RootState) => selectLastFetchedAt(selectCategoryState(state));

export const selectCategoryCreating = (state: RootState) => selectCreating(selectCategoryState(state));

export const selectCategoryUpdating = (state: RootState) => selectUpdating(selectCategoryState(state));

export const selectCategoryDeleting = (state: RootState) => selectDeleting(selectCategoryState(state));

export const selectCategoryIsMutating = (state: RootState) => selectIsMutating(selectCategoryState(state));

export const selectCategorySelected = (state: RootState) => selectCategoryState(state).selected;

export const selectCategoryById = (state: RootState, id: string): Category | null => selectById(selectCategories(state), id);

export const selectCategoryBySlug = (state: RootState, slug: string): Category | null => selectCategories(state).find((item) => item.slug === slug) ?? null;

export const selectRootCategories = (state: RootState): Category[] => selectCategories(state).filter((item) => item.parent === null);

export const selectCategoryChildren = (state: RootState, parentId: string): Category[] => selectCategories(state).filter((item) => item.parent === parentId);

export const selectCategoryOptions = (state: RootState) => selectCategories(state).map((item) => ({ value: item.id, label: item.name, parent: item.parent, depth: item.depth }));