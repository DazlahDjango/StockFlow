import { createSelector } from "@reduxjs/toolkit";
import type { RootState } from "@/store/types";
import {
    selectDetailError,
    selectDetailItem,
    selectDetailLoading,
} from "./base.selectors";

const selectReconciliationState = (state: RootState) => state.inventory.reconciliation.report;

export const selectReconciliationReport = (state: RootState) => selectDetailItem(selectReconciliationState(state));
export const selectReconciliationLoading = (state: RootState) => selectDetailLoading(selectReconciliationState(state));
export const selectReconciliationError = (state: RootState) => selectDetailError(selectReconciliationState(state));

export const selectReconciliationViolations = createSelector(selectReconciliationReport, (report) => report?.violations ?? []);
export const selectReconciliationHasViolations = createSelector(selectReconciliationReport, (report) => (report?.violations.length ?? 0) > 0);
export const selectReconciliationViolationCount = createSelector(selectReconciliationReport, (report) => report?.violations.length ?? 0);