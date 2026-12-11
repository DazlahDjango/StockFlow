import { combineReducers } from "@reduxjs/toolkit";
import salesActorReducer from "./actor.slice";
import customerReducer from "./customer.slice";
import orderReducer from "./order.slice";
import orderApprovalReducer from "./order_approval.slice";
import orderCancellationReducer from "./order_cancellation.slice";
import availabilityReducer from "./availability.slice";
import reservationReducer from "./reservation.slice";
import fulfilmentReducer from "./fulfilment.slice";
import dispatchReducer from "./dispatch.slice";
import returnReducer from "./return.slice";
import salesPolicyReducer from "./sales_policy.slice";
import noteReducer from "./note.slice";

export const salesReducer = combineReducers({
    actor: salesActorReducer,
    customers: customerReducer,
    orders: orderReducer,
    orderApprovals: orderApprovalReducer,
    cancellations: orderCancellationReducer,
    availability: availabilityReducer,
    reservations: reservationReducer,
    fulfilments: fulfilmentReducer,
    dispatches: dispatchReducer,
    returns: returnReducer,
    policies: salesPolicyReducer,
    notes: noteReducer,
});

export * from "./actor.slice";
export * from "./customer.slice";
export * from "./order.slice";
export * from "./order_approval.slice";
export * from "./order_cancellation.slice";
export * from "./availability.slice";
export * from "./reservation.slice";
export * from "./fulfilment.slice";
export * from "./dispatch.slice";
export * from "./return.slice";
export * from "./sales_policy.slice";
export * from "./note.slice";