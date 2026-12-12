// frontend/src/store/suppliers/selectors/bankAccount.selectors.ts

import type { RootState } from "@/store/types";
import { selectSuppliersState, selectItems, selectDetail, selectLoading, selectError, selectLastUpdated, selectIsEmpty, selectHasError } from "./base.selectors";

const selectBankAccountState = (state: RootState) => selectSuppliersState(state).bankAccounts;

export const selectBankAccountItems = (state: RootState) => selectItems(selectBankAccountState(state));
export const selectBankAccountDetail = (state: RootState) => selectDetail(selectBankAccountState(state));
export const selectBankAccountSensitive = (state: RootState) => selectBankAccountState(state).sensitive;
export const selectBankAccountLoading = (state: RootState) => selectLoading(selectBankAccountState(state));
export const selectBankAccountError = (state: RootState) => selectError(selectBankAccountState(state));
export const selectBankAccountLastUpdated = (state: RootState) => selectLastUpdated(selectBankAccountState(state));
export const selectBankAccountIsEmpty = (state: RootState) => selectIsEmpty(selectBankAccountState(state));
export const selectBankAccountHasError = (state: RootState) => selectHasError(selectBankAccountState(state));