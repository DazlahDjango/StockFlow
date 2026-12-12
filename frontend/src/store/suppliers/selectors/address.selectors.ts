// frontend/src/store/suppliers/selectors/address.selectors.ts

import type { RootState } from "@/store/types";
import { selectSuppliersState, selectItems, selectDetail, selectLoading, selectError, selectLastUpdated, selectIsEmpty, selectHasError } from "./base.selectors";

const selectAddressState = (state: RootState) => selectSuppliersState(state).addresses;

export const selectAddressItems = (state: RootState) => selectItems(selectAddressState(state));
export const selectAddressDetail = (state: RootState) => selectDetail(selectAddressState(state));
export const selectAddressLoading = (state: RootState) => selectLoading(selectAddressState(state));
export const selectAddressError = (state: RootState) => selectError(selectAddressState(state));
export const selectAddressLastUpdated = (state: RootState) => selectLastUpdated(selectAddressState(state));
export const selectAddressIsEmpty = (state: RootState) => selectIsEmpty(selectAddressState(state));
export const selectAddressHasError = (state: RootState) => selectHasError(selectAddressState(state));