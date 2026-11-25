import type { RootState } from "@/store";
import type { APIKey } from "@/types/accounts";
import {
    selectLoading, selectSubmitting, selectError,
    selectItems, selectPagination, selectEntity,
} from "./base.selectors";

const selectApiKeyState = (state: RootState) => state.accounts.apiKeys;

export const selectApiKeyList = (state: RootState) => selectItems(selectApiKeyState(state));
export const selectApiKeyPagination = (state: RootState) => selectPagination(selectApiKeyState(state));
export const selectApiKeyEntity = (state: RootState) => selectEntity(selectApiKeyState(state));

export const selectApiKeyLoading = (state: RootState) => selectLoading(selectApiKeyState(state));
export const selectApiKeySubmitting = (state: RootState) => selectSubmitting(selectApiKeyState(state));
export const selectApiKeyError = (state: RootState) => selectError(selectApiKeyState(state));

// Derived
export const selectActiveApiKeys = (state: RootState) =>
    selectApiKeyList(state).filter((k) => k.status === "active");