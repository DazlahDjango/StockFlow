import { combineReducers } from "@reduxjs/toolkit";
import { reasonReducer } from "./slices/reason.slice";
import { movementReducer } from "./slices/movement.slice";
import { balanceReducer } from "./slices/balance.slice";
import { reservationReducer } from "./slices/reservation.slice";
import { transferReducer } from "./slices/transfer.slice";
import { adjustmentReducer } from "./slices/adjustment.slice";
import { countReducer } from "./slices/count.slice";
import { reconciliationReducer } from "./slices/reconciliation.slice";

export const inventoryReducer = combineReducers({
    reasons: reasonReducer,
    movements: movementReducer,
    balances: balanceReducer,
    reservations: reservationReducer,
    transfers: transferReducer,
    adjustments: adjustmentReducer,
    counts: countReducer,
    reconciliation: reconciliationReducer,
});


export * from "./types";
export * from "./slices";
export * from "./selectors";
export * from "./middleware";