import { createSelector } from "@reduxjs/toolkit";
import type { RootState } from "@/store/types";
import type { GoodsReceiptStatus } from "@/types/procurement";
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

const selectGoodsReceiptListState = (state: RootState) => state.procurement.goodsReceipts.list;
const selectGoodsReceiptDetailState = (state: RootState) => state.procurement.goodsReceipts.detail;
const selectGoodsReceiptMutationState = (state: RootState) => state.procurement.goodsReceipts.mutation;

export const selectGoodsReceipts = (state: RootState) => selectListItems(selectGoodsReceiptListState(state));
export const selectGoodsReceiptListLoading = (state: RootState) => selectListLoading(selectGoodsReceiptListState(state));
export const selectGoodsReceiptListError = (state: RootState) => selectListError(selectGoodsReceiptListState(state));
export const selectGoodsReceiptListCount = (state: RootState) => selectListCount(selectGoodsReceiptListState(state));
export const selectGoodsReceiptListPage = (state: RootState) => selectListPage(selectGoodsReceiptListState(state));
export const selectGoodsReceiptListPageSize = (state: RootState) => selectListPageSize(selectGoodsReceiptListState(state));
export const selectGoodsReceiptListTotalPages = (state: RootState) => selectListTotalPages(selectGoodsReceiptListState(state));
export const selectGoodsReceiptListHasNext = (state: RootState) => selectListHasNext(selectGoodsReceiptListState(state));
export const selectGoodsReceiptListHasPrevious = (state: RootState) => selectListHasPrevious(selectGoodsReceiptListState(state));
export const selectGoodsReceiptListIsEmpty = (state: RootState) => selectListIsEmpty(selectGoodsReceiptListState(state));
export const selectGoodsReceiptListMeta = (state: RootState) => selectListMeta(selectGoodsReceiptListState(state));

export const selectGoodsReceiptDetail = (state: RootState) => selectDetailItem(selectGoodsReceiptDetailState(state));
export const selectGoodsReceiptDetailLoading = (state: RootState) => selectDetailLoading(selectGoodsReceiptDetailState(state));
export const selectGoodsReceiptDetailError = (state: RootState) => selectDetailError(selectGoodsReceiptDetailState(state));

export const selectGoodsReceiptMutationLoading = (state: RootState) => selectMutationLoading(selectGoodsReceiptMutationState(state));
export const selectGoodsReceiptMutationError = (state: RootState) => selectMutationError(selectGoodsReceiptMutationState(state));
export const selectGoodsReceiptMutationLastCompletedAt = (state: RootState) => selectMutationLastCompletedAt(selectGoodsReceiptMutationState(state));

export const selectGoodsReceiptById = (state: RootState, id: string) => selectById(selectGoodsReceipts(state), id);

export const selectGoodsReceiptsByStatus = createSelector(
    [selectGoodsReceipts, (_state: RootState, status: GoodsReceiptStatus) => status],
    (items, status) => items.filter((item) => item.status === status),
);

export const selectDraftGoodsReceipts = createSelector(selectGoodsReceipts, (items) => items.filter((item) => item.status === "draft"));
export const selectPostedGoodsReceipts = createSelector(selectGoodsReceipts, (items) => items.filter((item) => item.status === "posted"));

export const selectReceiptsForOrder = createSelector(
    [selectGoodsReceipts, (_state: RootState, orderId: string) => orderId],
    (items, orderId) => items.filter((item) => item.purchase_order === orderId),
);

export const selectGoodsReceiptLineCount = createSelector(selectGoodsReceiptDetail, (detail) => detail?.lines.length ?? 0);
export const selectGoodsReceiptTotalQuantity = createSelector(selectGoodsReceiptDetail, (detail) => {
    if (!detail) {
        return "0.0000";
    }
    return detail.lines.reduce((acc, line) => acc + Number(line.quantity || 0), 0).toFixed(4);
});
export const selectGoodsReceiptPostedLineCount = createSelector(selectGoodsReceiptDetail, (detail) => {
    if (!detail) {
        return 0;
    }
    return detail.lines.filter((line) => line.status === "posted").length;
});