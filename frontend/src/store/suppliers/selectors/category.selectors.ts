// frontend/src/store/suppliers/selectors/category.selectors.ts

import type { RootState } from "@/store/types";
import { selectSuppliersState, selectItems, selectDetail, selectLoading, selectError, selectLastUpdated, selectIsEmpty, selectHasError } from "./base.selectors";

const selectCategoryState = (state: RootState) => selectSuppliersState(state).categories;

export const selectCategoryItems = (state: RootState) => selectItems(selectCategoryState(state));
export const selectCategoryTree = (state: RootState) => selectCategoryState(state).tree;
export const selectCategoryDetail = (state: RootState) => selectDetail(selectCategoryState(state));
export const selectCategoryLoading = (state: RootState) => selectLoading(selectCategoryState(state));
export const selectCategoryError = (state: RootState) => selectError(selectCategoryState(state));
export const selectCategoryLastUpdated = (state: RootState) => selectLastUpdated(selectCategoryState(state));
export const selectCategoryIsEmpty = (state: RootState) => selectIsEmpty(selectCategoryState(state));
export const selectCategoryHasError = (state: RootState) => selectHasError(selectCategoryState(state));