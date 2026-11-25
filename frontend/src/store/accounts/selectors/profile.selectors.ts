import type { RootState } from "@/store";
import { selectEntity, selectLoading, selectSubmitting, selectError } from "./base.selectors";

const selectProfileState = (state: RootState) => state.accounts.profile;

export const selectProfile = (state: RootState) => selectEntity(selectProfileState(state));
export const selectProfileId = (state: RootState) => selectProfile(state)?.id ?? null;

export const selectProfileLoading = (state: RootState) => selectLoading(selectProfileState(state));
export const selectProfileSubmitting = (state: RootState) => selectSubmitting(selectProfileState(state));
export const selectProfileError = (state: RootState) => selectError(selectProfileState(state));

// Derived
export const selectProfileDisplayName = (state: RootState) => selectProfile(state)?.display_name || "";
export const selectProfileAvatarUrl = (state: RootState) => selectProfile(state)?.avatar_url || null;