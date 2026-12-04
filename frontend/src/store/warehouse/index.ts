import { combineReducers } from "@reduxjs/toolkit";
import { warehouseReducer } from "./slices/warehouse.slice";
import { locationReducer } from "./slices/location.slice";
import { assignmentReducer } from "./slices/assignment.slice";
import { capacityReducer } from "./slices/capacity.slice";
import { settingsReducer } from "./slices/settings.slice";

export const warehouseReducers = combineReducers({
    warehouses: warehouseReducer,
    locations: locationReducer,
    assignments: assignmentReducer,
    capacities: capacityReducer,
    settings: settingsReducer,
});

export * from "./slices";
export * from "./selectors";
export * from "./middleware";
export * from "./types";