import { createSelector } from "@reduxjs/toolkit";
import type { RootState } from "@/store/types";
import type { SequenceScope } from "@/types/procurement";
import {
    selectById,
    selectDetailError,
    selectDetailItem,
    selectDetailLoading,
    selectListCount,
    selectListError,
    selectListHasNext,
    selectListHasPrevious,
    selectListIsEmpty,
    selectListItems,
    selectListLoading,
    selectListMeta,
    selectListPage,
    selectListPageSize,
    selectListTotalPages,
    selectMutationError,
    selectMutationLastCompletedAt,
    selectMutationLoading,
} from "./base.selectors";

const selectSequenceListState = (state: RootState) => state.procurement.sequences.list;
const selectSequenceDetailState = (state: RootState) => state.procurement.sequences.detail;
const selectSequenceMutationState = (state: RootState) => state.procurement.sequences.mutation;

export const selectSequences = (state: RootState) => selectListItems(selectSequenceListState(state));
export const selectSequenceListLoading = (state: RootState) => selectListLoading(selectSequenceListState(state));
export const selectSequenceListError = (state: RootState) => selectListError(selectSequenceListState(state));
export const selectSequenceListCount = (state: RootState) => selectListCount(selectSequenceListState(state));
export const selectSequenceListPage = (state: RootState) => selectListPage(selectSequenceListState(state));
export const selectSequenceListPageSize = (state: RootState) => selectListPageSize(selectSequenceListState(state));
export const selectSequenceListTotalPages = (state: RootState) => selectListTotalPages(selectSequenceListState(state));
export const selectSequenceListHasNext = (state: RootState) => selectListHasNext(selectSequenceListState(state));
export const selectSequenceListHasPrevious = (state: RootState) => selectListHasPrevious(selectSequenceListState(state));
export const selectSequenceListIsEmpty = (state: RootState) => selectListIsEmpty(selectSequenceListState(state));
export const selectSequenceListMeta = (state: RootState) => selectListMeta(selectSequenceListState(state));

export const selectSequenceDetail = (state: RootState) => selectDetailItem(selectSequenceDetailState(state));
export const selectSequenceDetailLoading = (state: RootState) => selectDetailLoading(selectSequenceDetailState(state));
export const selectSequenceDetailError = (state: RootState) => selectDetailError(selectSequenceDetailState(state));

export const selectSequenceMutationLoading = (state: RootState) => selectMutationLoading(selectSequenceMutationState(state));
export const selectSequenceMutationError = (state: RootState) => selectMutationError(selectSequenceMutationState(state));
export const selectSequenceMutationLastCompletedAt = (state: RootState) => selectMutationLastCompletedAt(selectSequenceMutationState(state));

export const selectSequenceById = (state: RootState, id: string) => selectById(selectSequences(state), id);

export const selectSequencesByScope = createSelector(
    [selectSequences, (_state: RootState, scope: SequenceScope) => scope],
    (items, scope) => items.filter((item) => item.scope === scope),
);

export const selectActiveSequences = createSelector(selectSequences, (items) => items.filter((item) => item.is_active));
export const selectPurchaseRequestSequences = createSelector(selectSequences, (items) => items.filter((item) => item.scope === "purchase_request"));
export const selectPurchaseOrderSequences = createSelector(selectSequences, (items) => items.filter((item) => item.scope === "purchase_order"));
export const selectGoodsReceiptSequences = createSelector(selectSequences, (items) => items.filter((item) => item.scope === "goods_receipt"));

export const selectSequencePreview = createSelector(selectSequenceDetail, (detail) => {
    if (!detail) {
        return "";
    }
    return `${detail.prefix}-${String(detail.next_value).padStart(detail.padding, "0")}`;
});