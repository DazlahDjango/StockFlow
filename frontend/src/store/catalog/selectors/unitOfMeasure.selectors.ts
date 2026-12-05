// frontend/src/store/catalog/selectors/unitOfMeasure.selectors.ts

import type { RootState } from "@/store/types";
import type { UnitOfMeasure } from "@/types/catalog";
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

export const selectUnitOfMeasureState = (state: RootState) => state.catalog.unitsOfMeasure;

export const selectUnitsOfMeasure = (state: RootState) => selectItems(selectUnitOfMeasureState(state));

export const selectUnitOfMeasureCount = (state: RootState) => selectCount(selectUnitOfMeasureState(state));

export const selectUnitOfMeasurePage = (state: RootState) => selectPage(selectUnitOfMeasureState(state));

export const selectUnitOfMeasurePageSize = (state: RootState) => selectPageSize(selectUnitOfMeasureState(state));

export const selectUnitOfMeasureTotalPages = (state: RootState) => selectTotalPages(selectUnitOfMeasureState(state));

export const selectUnitOfMeasureNext = (state: RootState) => selectNext(selectUnitOfMeasureState(state));

export const selectUnitOfMeasurePrevious = (state: RootState) => selectPrevious(selectUnitOfMeasureState(state));

export const selectUnitOfMeasureHasNext = (state: RootState) => selectHasNext(selectUnitOfMeasureState(state));

export const selectUnitOfMeasureHasPrevious = (state: RootState) => selectHasPrevious(selectUnitOfMeasureState(state));

export const selectUnitOfMeasureLoading = (state: RootState) => selectLoading(selectUnitOfMeasureState(state));

export const selectUnitOfMeasureError = (state: RootState) => selectError(selectUnitOfMeasureState(state));

export const selectUnitOfMeasureHasError = (state: RootState) => selectHasError(selectUnitOfMeasureState(state));

export const selectUnitOfMeasureIsEmpty = (state: RootState) => selectIsEmpty(selectUnitOfMeasureState(state));

export const selectUnitOfMeasureLastFetchedAt = (state: RootState) => selectLastFetchedAt(selectUnitOfMeasureState(state));

export const selectUnitOfMeasureCreating = (state: RootState) => selectCreating(selectUnitOfMeasureState(state));

export const selectUnitOfMeasureUpdating = (state: RootState) => selectUpdating(selectUnitOfMeasureState(state));

export const selectUnitOfMeasureDeleting = (state: RootState) => selectDeleting(selectUnitOfMeasureState(state));

export const selectUnitOfMeasureIsMutating = (state: RootState) => selectIsMutating(selectUnitOfMeasureState(state));

export const selectUnitOfMeasureSelected = (state: RootState) => selectUnitOfMeasureState(state).selected;

export const selectUnitOfMeasureById = (state: RootState, id: string): UnitOfMeasure | null => selectById(selectUnitsOfMeasure(state), id);

export const selectUnitOfMeasureByCode = (state: RootState, code: string): UnitOfMeasure | null => selectUnitsOfMeasure(state).find((item) => item.code === code) ?? null;

export const selectBaseUnitsOfMeasure = (state: RootState): UnitOfMeasure[] => selectUnitsOfMeasure(state).filter((item) => item.is_base_unit);

export const selectDefaultUnitsOfMeasure = (state: RootState): UnitOfMeasure[] => selectUnitsOfMeasure(state).filter((item) => item.is_default);

export const selectUnitOfMeasureOptions = (state: RootState) => selectUnitsOfMeasure(state).map((item) => ({ value: item.id, label: `${item.name} (${item.code})`, code: item.code, symbol: item.symbol }));