import type { RootState } from "@/store";
import type { MFADevice } from "@/types/accounts";
import {
    selectLoading, selectSubmitting, selectError,
    selectItems, selectPagination, selectEntity,
} from "./base.selectors";

const selectMfaState = (state: RootState) => state.accounts.mfa;

export const selectMfaDeviceList = (state: RootState) => selectItems(selectMfaState(state));
export const selectMfaPagination = (state: RootState) => selectPagination(selectMfaState(state));
export const selectMfaDevice = (state: RootState) => selectEntity(selectMfaState(state));

export const selectMfaLoading = (state: RootState) => selectLoading(selectMfaState(state));
export const selectMfaSubmitting = (state: RootState) => selectSubmitting(selectMfaState(state));
export const selectMfaError = (state: RootState) => selectError(selectMfaState(state));

// Derived
export const selectPrimaryMfaDevice = (state: RootState) =>
    selectMfaDeviceList(state).find((d) => d.is_primary && d.is_active);

export const selectHasActiveMfa = (state: RootState) =>
    selectMfaDeviceList(state).some((d) => d.is_active && d.confirmed);