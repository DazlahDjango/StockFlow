// frontend/src/store/suppliers/selectors/base.selectors.ts

import type { RootState } from "@/store/types";
import type { SuppliersState } from "../types";

export type SupplierSliceKey = keyof SuppliersState;

export const selectSuppliersState = (state: RootState): SuppliersState => state.suppliers;

export const selectSupplierSlice = <K extends SupplierSliceKey>(key: K) => (state: RootState) => state.suppliers[key];

export const selectItems = <T>(slice: { items: T[] }) => slice.items;

export const selectDetail = <T>(slice: { detail: T | null }) => slice.detail;

export const selectLoading = <T extends { loading: boolean }>(slice: T) => slice.loading;

export const selectError = <T extends { error: string | null }>(slice: T) => slice.error;

export const selectLastUpdated = <T extends { lastUpdated: number | null }>(slice: T) => slice.lastUpdated;

export const selectIsEmpty = <T extends { items: unknown[]; loading: boolean }>(slice: T) => slice.items.length === 0 && !slice.loading;

export const selectHasError = <T extends { error: string | null }>(slice: T) => slice.error !== null;

export const selectById = <T extends { id: number }>(items: T[], id: number) => items.find((item) => item.id === id) ?? null;