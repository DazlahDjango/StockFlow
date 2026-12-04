import { combineReducers } from "@reduxjs/toolkit";
import { accountsReducer } from "@/store/accounts";
import { tenantsReducers } from "./tenants";
import { warehouseReducers } from "@/store/warehouse";

export const rootReducer = combineReducers({
    accounts: accountsReducer,
    tenants: tenantsReducers,
    warehouse: warehouseReducers,
});