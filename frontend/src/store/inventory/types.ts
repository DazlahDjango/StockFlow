import type { InventoryApiError, InventoryCancelledError } from "@/services/inventory";
import type {
    StockMovementReason,
    StockMovement,
    MovementHistoryEntry,
    BalanceExplanation,
    StockBalance,
    AvailabilitySnapshot,
    StockReservation,
    StockTransfer,
    StockAdjustment,
    StockCount,
    VarianceReport,
    ReconciliationReport,
} from "@/types/inventory";

export interface InventorySliceError {
    code: string;
    message: string;
    status: number;
    details: Array<{ field?: string; message: string; code?: string }>;
}

export interface InventoryListState<T> {
    items: T[];
    page: number;
    pageSize: number;
    totalCount: number;
    totalPages: number;
    next: string | null;
    previous: string | null;
    loading: boolean;
    error: InventorySliceError | null;
}

export interface InventoryDetailState<T> {
    item: T | null;
    loading: boolean;
    error: InventorySliceError | null;
}

export interface InventoryMutationState {
    loading: boolean;
    error: InventorySliceError | null;
    lastCompletedAt: string | null;
}

export interface ReasonState {
    list: InventoryListState<StockMovementReason>;
    detail: InventoryDetailState<StockMovementReason>;
    mutation: InventoryMutationState;
}

export interface MovementState {
    list: InventoryListState<StockMovement>;
    detail: InventoryDetailState<StockMovement>;
    history: InventoryListState<MovementHistoryEntry>;
    explanation: InventoryDetailState<BalanceExplanation>;
}

export interface BalanceState {
    list: InventoryListState<StockBalance>;
    detail: InventoryDetailState<StockBalance>;
    availability: InventoryDetailState<AvailabilitySnapshot>;
}

export interface ReservationState {
    list: InventoryListState<StockReservation>;
    detail: InventoryDetailState<StockReservation>;
    mutation: InventoryMutationState;
}

export interface TransferState {
    list: InventoryListState<StockTransfer>;
    detail: InventoryDetailState<StockTransfer>;
    mutation: InventoryMutationState;
}

export interface AdjustmentState {
    list: InventoryListState<StockAdjustment>;
    detail: InventoryDetailState<StockAdjustment>;
    mutation: InventoryMutationState;
}

export interface CountState {
    list: InventoryListState<StockCount>;
    detail: InventoryDetailState<StockCount>;
    variance: InventoryDetailState<VarianceReport>;
    mutation: InventoryMutationState;
}

export interface ReconciliationState {
    report: InventoryDetailState<ReconciliationReport>;
}

export interface InventoryState {
    reasons: ReasonState;
    movements: MovementState;
    balances: BalanceState;
    reservations: ReservationState;
    transfers: TransferState;
    adjustments: AdjustmentState;
    counts: CountState;
    reconciliation: ReconciliationState;
}

export interface MovementState {
    list: InventoryListState<StockMovement>;
    detail: InventoryDetailState<StockMovement>;
    history: InventoryListState<MovementHistoryEntry>;
    explanation: InventoryDetailState<BalanceExplanation>;
    mutation: InventoryMutationState; // ADDED
}

export type InventoryError = InventoryApiError | InventoryCancelledError;